#include <cuda_runtime.h>
#include <algorithm>
#include <chrono>
#include <cmath>
#include <cstdlib>
#include <fstream>
#include <iomanip>
#include <iostream>
#include <random>
#include <string>
#include <vector>

#define CUDA_CHECK(call) do { cudaError_t e = (call); if (e != cudaSuccess) { \
    std::cerr << "CUDA error: " << cudaGetErrorString(e) << " at line " << __LINE__ << "\n"; \
    std::exit(EXIT_FAILURE); } } while (0)

constexpr int BLOCK = 256;
constexpr int WARP = 32;
constexpr int WARPS = BLOCK / WARP;
constexpr float EPS = 1.0e-5f;

__device__ __forceinline__ float warpSum(float v) {
    for (int d = 16; d > 0; d >>= 1) v += __shfl_down_sync(0xffffffffu, v, d);
    return v;
}
__device__ __forceinline__ float warpMax(float v) {
    for (int d = 16; d > 0; d >>= 1) v = fmaxf(v, __shfl_down_sync(0xffffffffu, v, d));
    return v;
}
__device__ __forceinline__ float sharedSum(float v, float* s) {
    int t = threadIdx.x; s[t] = v; __syncthreads();
    for (int d = BLOCK / 2; d; d >>= 1) { if (t < d) s[t] += s[t + d]; __syncthreads(); }
    return s[0];
}
__device__ __forceinline__ float sharedMax(float v, float* s) {
    int t = threadIdx.x; s[t] = v; __syncthreads();
    for (int d = BLOCK / 2; d; d >>= 1) { if (t < d) s[t] = fmaxf(s[t], s[t + d]); __syncthreads(); }
    return s[0];
}
__device__ __forceinline__ float warpBlockSum(float v, float* partial) {
    int lane = threadIdx.x & 31, warp = threadIdx.x >> 5;
    v = warpSum(v);
    if (lane == 0) partial[warp] = v;
    __syncthreads();
    float total = 0.0f;
    if (warp == 0) { total = lane < WARPS ? partial[lane] : 0.0f; total = warpSum(total); }
    if (lane == 0 && warp == 0) partial[0] = total;
    __syncthreads();
    return partial[0];
}
__device__ __forceinline__ float warpBlockMax(float v, float* partial) {
    int lane = threadIdx.x & 31, warp = threadIdx.x >> 5;
    v = warpMax(v);
    if (lane == 0) partial[warp] = v;
    __syncthreads();
    float result = -3.402823466e+38F;
    if (warp == 0) { result = lane < WARPS ? partial[lane] : -3.402823466e+38F; result = warpMax(result); }
    if (lane == 0 && warp == 0) partial[0] = result;
    __syncthreads();
    return partial[0];
}

__global__ void softmaxBasic(const float* x, float* y, int cols) {
    int row = blockIdx.x, tid = threadIdx.x;
    const float* in = x + (size_t)row * cols; float* out = y + (size_t)row * cols;
    __shared__ float s[BLOCK];
    float m = -3.402823466e+38F;
    for (int c = tid; c < cols; c += BLOCK) m = fmaxf(m, in[c]);
    m = sharedMax(m, s);
    float sum = 0.0f;
    for (int c = tid; c < cols; c += BLOCK) { float e = expf(in[c] - m); out[c] = e; sum += e; }
    sum = sharedSum(sum, s);
    for (int c = tid; c < cols; c += BLOCK) out[c] /= sum;
}
__global__ void softmaxWarp(const float* x, float* y, int cols) {
    int row = blockIdx.x, tid = threadIdx.x;
    const float* in = x + (size_t)row * cols; float* out = y + (size_t)row * cols;
    __shared__ float p[WARPS];
    float m = -3.402823466e+38F;
    for (int c = tid; c < cols; c += BLOCK) m = fmaxf(m, in[c]);
    m = warpBlockMax(m, p);
    float sum = 0.0f;
    for (int c = tid; c < cols; c += BLOCK) { float e = expf(in[c] - m); out[c] = e; sum += e; }
    sum = warpBlockSum(sum, p);
    for (int c = tid; c < cols; c += BLOCK) out[c] /= sum;
}
__global__ void layernormBasic(const float* x, float* y, int cols, float eps) {
    int row = blockIdx.x, tid = threadIdx.x;
    const float* in = x + (size_t)row * cols; float* out = y + (size_t)row * cols;
    __shared__ float s[BLOCK];
    float sum = 0.0f;
    for (int c = tid; c < cols; c += BLOCK) sum += in[c];
    float mean = sharedSum(sum, s) / cols;
    float sq = 0.0f;
    for (int c = tid; c < cols; c += BLOCK) { float d = in[c] - mean; sq += d * d; }
    float var = sharedSum(sq, s) / cols;
    float inv = rsqrtf(var + eps);
    for (int c = tid; c < cols; c += BLOCK) out[c] = (in[c] - mean) * inv;
}
__global__ void layernormWarp(const float* x, float* y, int cols, float eps) {
    int row = blockIdx.x, tid = threadIdx.x;
    const float* in = x + (size_t)row * cols; float* out = y + (size_t)row * cols;
    __shared__ float p[WARPS];
    float sum = 0.0f;
    for (int c = tid; c < cols; c += BLOCK) sum += in[c];
    float mean = warpBlockSum(sum, p) / cols;
    float sq = 0.0f;
    for (int c = tid; c < cols; c += BLOCK) { float d = in[c] - mean; sq += d * d; }
    float var = warpBlockSum(sq, p) / cols;
    float inv = rsqrtf(var + eps);
    for (int c = tid; c < cols; c += BLOCK) out[c] = (in[c] - mean) * inv;
}

struct Ref { std::vector<float> sm, ln; };
Ref cpuRef(const std::vector<float>& x, int rows, int cols) {
    Ref r; r.sm.resize(x.size()); r.ln.resize(x.size());
    for (int i = 0; i < rows; ++i) {
        size_t o = (size_t)i * cols;
        float mx = x[o]; for (int j = 1; j < cols; ++j) mx = std::max(mx, x[o+j]);
        double den = 0;
        for (int j = 0; j < cols; ++j) { r.sm[o+j] = std::exp(x[o+j]-mx); den += r.sm[o+j]; }
        for (int j = 0; j < cols; ++j) r.sm[o+j] = (float)(r.sm[o+j]/den);
        double mean = 0; for (int j = 0; j < cols; ++j) mean += x[o+j]; mean /= cols;
        double var = 0; for (int j = 0; j < cols; ++j) { double d=x[o+j]-mean; var += d*d; } var /= cols;
        double inv = 1.0/std::sqrt(var+EPS);
        for (int j = 0; j < cols; ++j) r.ln[o+j] = (float)((x[o+j]-mean)*inv);
    }
    return r;
}
float maxError(const std::vector<float>& a, const std::vector<float>& b) {
    float e=0; for (size_t i=0;i<a.size();++i) e=std::max(e,std::fabs(a[i]-b[i])); return e;
}
float rowSumErr(const std::vector<float>& a, int rows, int cols) {
    float e=0; for(int r=0;r<rows;++r){ double s=0; for(int c=0;c<cols;++c)s+=a[(size_t)r*cols+c]; e=std::max(e,(float)std::fabs(s-1.0)); } return e;
}
void saveBin(const std::string& name, const std::vector<float>& v) {
    std::ofstream f(name,std::ios::binary); f.write((const char*)v.data(),(std::streamsize)(v.size()*sizeof(float)));
}
template<class Launch>
float timeKernel(Launch launch) {
    for(int i=0;i<5;++i) launch();
    CUDA_CHECK(cudaGetLastError()); CUDA_CHECK(cudaDeviceSynchronize());
    cudaEvent_t a,b; CUDA_CHECK(cudaEventCreate(&a)); CUDA_CHECK(cudaEventCreate(&b));
    constexpr int N=30; CUDA_CHECK(cudaEventRecord(a));
    for(int i=0;i<N;++i) launch();
    CUDA_CHECK(cudaEventRecord(b)); CUDA_CHECK(cudaEventSynchronize(b));
    float ms=0; CUDA_CHECK(cudaEventElapsedTime(&ms,a,b));
    CUDA_CHECK(cudaEventDestroy(a)); CUDA_CHECK(cudaEventDestroy(b)); CUDA_CHECK(cudaGetLastError());
    return ms/N;
}
int main(int argc,char** argv) {
    int rows=1024, cols=256;
    if(argc>=3){ rows=std::stoi(argv[1]); cols=std::stoi(argv[2]); }
    if(rows<=0||cols<=0){ std::cerr<<"Rows and columns must be positive.\n"; return 1; }
    cudaDeviceProp prop{}; int dev=0; CUDA_CHECK(cudaGetDevice(&dev)); CUDA_CHECK(cudaGetDeviceProperties(&prop,dev));
    std::cout<<"Warp-Level CUDA Reductions for Softmax and LayerNorm\nGPU: "<<prop.name
             <<"\nCompute capability: "<<prop.major<<"."<<prop.minor
             <<"\nRows: "<<rows<<"  Columns: "<<cols<<"\n";
    std::vector<float> x((size_t)rows*cols); std::mt19937 gen(42); std::uniform_real_distribution<float> d(-5,5);
    for(float& v:x)v=d(gen);
    auto c0=std::chrono::high_resolution_clock::now(); Ref ref=cpuRef(x,rows,cols);
    auto c1=std::chrono::high_resolution_clock::now();
    double cpuMs=std::chrono::duration<double,std::milli>(c1-c0).count();
    size_t bytes=x.size()*sizeof(float); float *dx=nullptr,*dy0=nullptr,*dy1=nullptr;
    CUDA_CHECK(cudaMalloc(&dx,bytes)); CUDA_CHECK(cudaMalloc(&dy0,bytes)); CUDA_CHECK(cudaMalloc(&dy1,bytes));
    CUDA_CHECK(cudaMemcpy(dx,x.data(),bytes,cudaMemcpyHostToDevice));
    auto smBasic=[&](){softmaxBasic<<<rows,BLOCK>>>(dx,dy0,cols);};
    auto smWarp=[&](){softmaxWarp<<<rows,BLOCK>>>(dx,dy1,cols);};
    auto lnBasic=[&](){layernormBasic<<<rows,BLOCK>>>(dx,dy0,cols,EPS);};
    auto lnWarp=[&](){layernormWarp<<<rows,BLOCK>>>(dx,dy1,cols,EPS);};
    float sm0=timeKernel(smBasic), sm1=timeKernel(smWarp);
    std::vector<float> out0(x.size()),out1(x.size());
    CUDA_CHECK(cudaMemcpy(out0.data(),dy0,bytes,cudaMemcpyDeviceToHost));
    CUDA_CHECK(cudaMemcpy(out1.data(),dy1,bytes,cudaMemcpyDeviceToHost));
    float smErr0=maxError(ref.sm,out0), smErr1=maxError(ref.sm,out1);
    float smRow0=rowSumErr(out0,rows,cols), smRow1=rowSumErr(out1,rows,cols);
    float ln0=timeKernel(lnBasic), ln1=timeKernel(lnWarp);
    CUDA_CHECK(cudaMemcpy(out0.data(),dy0,bytes,cudaMemcpyDeviceToHost));
    CUDA_CHECK(cudaMemcpy(out1.data(),dy1,bytes,cudaMemcpyDeviceToHost));
    float lnErr0=maxError(ref.ln,out0), lnErr1=maxError(ref.ln,out1);
    saveBin("results/input.bin",x); saveBin("results/softmax_reference.bin",ref.sm); saveBin("results/layernorm_reference.bin",ref.ln);
    std::ofstream csv("results/performance.csv",std::ios::app);
    if(csv.tellp()==0) csv<<"rows,cols,cpu_reference_ms,softmax_basic_ms,softmax_warp_ms,softmax_basic_max_error,softmax_warp_max_error,layernorm_basic_ms,layernorm_warp_ms,layernorm_basic_max_error,layernorm_warp_max_error\n";
    csv<<rows<<","<<cols<<","<<cpuMs<<","<<sm0<<","<<sm1<<","<<smErr0<<","<<smErr1<<","<<ln0<<","<<ln1<<","<<lnErr0<<","<<lnErr1<<"\n";
    std::cout<<std::fixed<<std::setprecision(6);
    std::cout<<"\nCPU reference: "<<cpuMs<<" ms\n";
    std::cout<<"\nSOFTMAX\nBasic shared reduction: "<<sm0<<" ms, max error "<<smErr0<<", row-sum error "<<smRow0
             <<"\nWarp shuffle reduction: "<<sm1<<" ms, max error "<<smErr1<<", row-sum error "<<smRow1<<"\n";
    std::cout<<"\nLAYERNORM\nBasic shared reduction: "<<ln0<<" ms, max error "<<lnErr0
             <<"\nWarp shuffle reduction: "<<ln1<<" ms, max error "<<lnErr1<<"\n";
    std::cout<<"\nCSV appended to results/performance.csv\n";
    CUDA_CHECK(cudaFree(dx)); CUDA_CHECK(cudaFree(dy0)); CUDA_CHECK(cudaFree(dy1));
    return (smErr0<2e-4f && smErr1<2e-4f && lnErr0<2e-4f && lnErr1<2e-4f) ? 0 : 2;
}

