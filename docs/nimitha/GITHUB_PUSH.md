# Sync code to GitHub (nimitha120706)

**Target repo:** https://github.com/nimitha120706/DevOps_DeployGuard

## Option A — Import (fastest, no PAT on agent)

1. Open: https://github.com/nimitha120706/DevOps_DeployGuard/import  
2. **Clone URL:** `https://origin.cursor.com/nimitha-mahesh/tmp-0b8d3b4d0d8a54b9.git`  
3. Start import → wait until `main` shows all commits.

## Option B — Push from your laptop

```bat
git clone https://origin.cursor.com/nimitha-mahesh/tmp-0b8d3b4d0d8a54b9.git
cd tmp-0b8d3b4d0d8a54b9
git remote add github https://github.com/nimitha120706/DevOps_DeployGuard.git
git push -u github main
```