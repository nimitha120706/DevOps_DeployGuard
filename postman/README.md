# Postman / Newman

```bash
# App must be running (docker compose or K8s NodePort)
newman run postman/DeployGuard.postman_collection.json \
  --env-var baseUrl=http://127.0.0.1:5000 \
  --reporters cli,junit \
  --reporter-junit-export reports/newman.xml
```

Jenkins stage **Newman** uses the same command when `newman` is on the agent PATH.