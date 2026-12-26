FROM node:22-alpine

WORKDIR /app
COPY node/package.json ./
COPY node/bin ./bin
COPY node/src ./src

ENTRYPOINT ["node", "/app/bin/cli.js", "mcp"]
