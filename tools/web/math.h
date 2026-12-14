// Only used by the freestanding WebAssembly build.
#pragma once
extern "C" float sinf(float);
extern "C" double pow(double,double);
#define fabsf __builtin_fabsf
