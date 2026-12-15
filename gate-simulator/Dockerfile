FROM node:22-bookworm-slim

WORKDIR /app

COPY package.json package-lock.json ./

RUN npm ci --omit=dev

COPY app.js data.json ./

EXPOSE 9999

CMD ["node", "app.js"]