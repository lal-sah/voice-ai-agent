# Build the static site, then serve it with nginx.
FROM node:20-slim AS build
WORKDIR /app
# Token server URL is baked at build time; override with --build-arg.
ARG VITE_TOKEN_SERVER_URL=http://localhost:8080
ENV VITE_TOKEN_SERVER_URL=$VITE_TOKEN_SERVER_URL
COPY package.json package-lock.json ./
RUN npm ci
COPY . .
RUN npm run build

FROM nginx:1.27-alpine
COPY --from=build /app/dist /usr/share/nginx/html
COPY nginx.conf /etc/nginx/conf.d/default.conf
EXPOSE 80
