# One image serves the API and the built SPA (backend/app/main.py mounts frontend/dist).
FROM node:26-alpine AS web
RUN npm install -g npm@11
WORKDIR /app/frontend
COPY frontend/package.json frontend/package-lock.json ./
RUN npm ci
COPY frontend/ ./
ARG VITE_YANDEX_MAPS_API_KEY=""
ARG VITE_MAP_PROVIDER="auto"
ARG VITE_MAP_TILES_URL=""
ARG VITE_MAP_TILES_ATTRIBUTION=""
ENV VITE_YANDEX_MAPS_API_KEY=$VITE_YANDEX_MAPS_API_KEY VITE_MAP_PROVIDER=$VITE_MAP_PROVIDER \
    VITE_MAP_TILES_URL=$VITE_MAP_TILES_URL VITE_MAP_TILES_ATTRIBUTION=$VITE_MAP_TILES_ATTRIBUTION
RUN npm run build

FROM python:3.12-slim
WORKDIR /app/backend
COPY backend/requirements.txt ./
RUN pip install --no-cache-dir -r requirements.txt
COPY backend/app ./app
COPY --from=web /app/frontend/dist /app/frontend/dist
EXPOSE 8000
CMD ["uvicorn", "app.main:app", "--host", "0.0.0.0", "--port", "8000"]
