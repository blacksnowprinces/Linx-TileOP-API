#ifndef PTO_TILEOP_ABI_HPP
#define PTO_TILEOP_ABI_HPP

#define TILEOP_REQUIRED_ABI_VERSION 1

#if !defined(__linx_tileop_abi_min__) || !defined(__linx_tileop_abi_max__)
#error "Linx compiler does not advertise the TileOP ABI range"
#elif TILEOP_REQUIRED_ABI_VERSION < __linx_tileop_abi_min__ || \
      TILEOP_REQUIRED_ABI_VERSION > __linx_tileop_abi_max__
#error "Incompatible Linx compiler and TileOP ABI versions"
#endif

#endif
