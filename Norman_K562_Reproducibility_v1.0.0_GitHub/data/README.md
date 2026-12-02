# Norman K562 CRISPR activation screen

Use `NormanWeissman2019_filtered.h5ad` from the fixed scPerturb archive, Zenodo record 7041849. The original study is GEO GSE133344. The archived file is 698,680,199 bytes and has MD5 `c870e6967d91c017d9da827bab183cd6`. [Zenodo record](https://zenodo.org/records/7041849) · [GEO series](https://www.ncbi.nlm.nih.gov/geo/query/acc.cgi?acc=GSE133344)

From the repository root, download the archive member and verify it before analysis. On Windows, use `curl.exe` in place of `curl` if PowerShell resolves `curl` to an alias.

```sh
curl -fL --retry 3 -o data/NormanWeissman2019_filtered.h5ad "https://zenodo.org/records/7041849/files/NormanWeissman2019_filtered.h5ad?download=1"
python -c "import hashlib; from pathlib import Path; f=Path('data/NormanWeissman2019_filtered.h5ad').open('rb'); md5=hashlib.file_digest(f,'md5').hexdigest(); f.close(); print(md5); raise SystemExit(md5 != 'c870e6967d91c017d9da827bab183cd6')"
```

The checksum command exits with status 1 on mismatch. The benchmark also verifies MD5 before reading the matrix. Keep the H5AD in local storage.
