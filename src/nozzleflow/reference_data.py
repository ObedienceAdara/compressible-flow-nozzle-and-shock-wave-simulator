"""NASA CDV analytical reference data loading and parsing.

Files are fetched only when explicitly requested. NASA's URLs are hard-coded
in this module to make the external source auditable and limit URL input risk.
"""
from __future__ import annotations

from dataclasses import dataclass
from pathlib import Path
import math
from urllib.request import Request, urlopen

import numpy as np
from numpy.typing import NDArray

INCH_TO_M=0.0254
PSI_TO_PA=6894.757293168

NASA_CDV_DATASETS={
    "pressure_p89":("pressure_pa","https://www.grc.nasa.gov/www/wind/valid/cdv/axial.Pex.p89.gen"),
    "mach_p89":("mach","https://www.grc.nasa.gov/www/wind/valid/cdv/axial.Mex.p89.gen"),
    "pressure_p75":("pressure_pa","https://www.grc.nasa.gov/www/wind/valid/cdv/axial.Pex.p75.gen"),
    "mach_p75":("mach","https://www.grc.nasa.gov/www/wind/valid/cdv/axial.Mex.p75.gen"),
    "pressure_p16":("pressure_pa","https://www.grc.nasa.gov/www/wind/valid/cdv/axial.Pex.p16.gen"),
    "mach_p16":("mach","https://www.grc.nasa.gov/www/wind/valid/cdv/axial.Mex.p16.gen"),
}


@dataclass(frozen=True)
class ReferenceDistribution:
    """Reference values converted to SI axial coordinate and value units."""
    x_m: NDArray[np.float64]
    values: NDArray[np.float64]
    quantity: str
    source_url: str
    name: str

    def __post_init__(self)->None:
        x=np.asarray(self.x_m,dtype=float).copy()
        y=np.asarray(self.values,dtype=float).copy()
        if x.ndim!=1 or y.ndim!=1 or x.size!=y.size or x.size<2:
            raise ValueError("Reference x and values must be 1-D arrays of equal length >= 2.")
        if not np.all(np.isfinite(x)) or not np.all(np.isfinite(y)):
            raise ValueError("Reference values must be finite.")
        if np.any(np.diff(x)<0.0):
            raise ValueError("Reference axial coordinates must be non-decreasing.")
        if self.quantity not in ("mach","pressure_pa"):
            raise ValueError("quantity must be 'mach' or 'pressure_pa'.")
        if self.quantity=="mach" and np.any(y<0.0):
            raise ValueError("Mach reference values cannot be negative.")
        if self.quantity=="pressure_pa" and np.any(y<=0.0):
            raise ValueError("Pressure reference values must be positive.")
        x.setflags(write=False);y.setflags(write=False)
        object.__setattr__(self,"x_m",x);object.__setattr__(self,"values",y)


def parse_nasa_gen(
    text: str,
    quantity: str,
    source_url: str = "",
    name: str = "NASA CDV analytical distribution",
) -> ReferenceDistribution:
    """Parse a NASA .gen distribution, converting inches to m and psi to Pa.

    Header rows and rows that do not contain two numeric columns are ignored.
    The original source file should be retained separately if byte-level
    provenance matters. Rows around shocks are intentionally not sorted/smoothed.
    """
    if quantity not in ("mach","pressure_pa"):
        raise ValueError("quantity must be 'mach' or 'pressure_pa'.")
    rows=[]
    for line in text.splitlines():
        tokens=line.split()
        if len(tokens)<2:
            continue
        try:
            x,y=float(tokens[0]),float(tokens[1])
        except ValueError:
            continue
        if math.isfinite(x) and math.isfinite(y):
            rows.append((x,y))
    if len(rows)<2:
        raise ValueError("Could not find at least two numeric two-column rows in reference text.")
    arr=np.asarray(rows,dtype=float)
    x_m=arr[:,0]*INCH_TO_M
    values=arr[:,1] if quantity=="mach" else arr[:,1]*PSI_TO_PA
    return ReferenceDistribution(x_m,values,quantity,source_url,name)


def load_nasa_cdv_distribution(
    dataset: str,
    cache_directory: str | Path | None = None,
    refresh: bool = False,
    timeout_seconds: float = 20.0,
) -> ReferenceDistribution:
    """Download or read one of the six NASA CDV distributions by its fixed key.

    Supported keys: pressure_p89, mach_p89, pressure_p75, mach_p75,
    pressure_p16, and mach_p16. With a cache directory, the raw file is
    retained unchanged and subsequent calls use it unless refresh=True.
    """
    if dataset not in NASA_CDV_DATASETS:
        raise ValueError(f"Unknown NASA CDV dataset {dataset!r}; choose from {sorted(NASA_CDV_DATASETS)}.")
    quantity,url=NASA_CDV_DATASETS[dataset]
    raw_name=url.rsplit("/",1)[-1]
    cache_path=Path(cache_directory)/raw_name if cache_directory is not None else None
    text=None
    if cache_path is not None and cache_path.exists() and not refresh:
        text=cache_path.read_text(encoding="utf-8")
    else:
        timeout=float(timeout_seconds)
        if not math.isfinite(timeout) or timeout<=0.0:
            raise ValueError("timeout_seconds must be positive and finite.")
        request=Request(url,headers={"User-Agent":"nozzleflow educational verification project"})
        with urlopen(request,timeout=timeout) as response:
            body=response.read()
            text=body.decode("utf-8")
        if cache_path is not None:
            cache_path.parent.mkdir(parents=True,exist_ok=True)
            cache_path.write_text(text,encoding="utf-8")
    return parse_nasa_gen(text,quantity,url,dataset)
