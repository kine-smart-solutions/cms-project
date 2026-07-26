FROM node:22-alpine

WORKDIR /app

COPY package.json package-lock.json* ./
RUN npm install

COPY . .

# Pages call headers() to pick a tenant, so nothing prerenders at build time --
# this compiles the bundle without needing the API to be up.
RUN npm run build

EXPOSE 3000

CMD ["npm", "run", "start"]
