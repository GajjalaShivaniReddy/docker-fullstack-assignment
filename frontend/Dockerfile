# Lightweight official Node.js Alpine image
FROM node:20-alpine

# Set working directory inside the container
WORKDIR /app

# Copy package manifests and install production dependencies
COPY package*.json ./
RUN npm ci --omit=dev

# Copy application source and static assets
COPY server.js ./
COPY public ./public

# Default environment configuration (overridden in docker-compose.yaml)
ENV NODE_ENV=production
ENV PORT=3000
ENV BACKEND_URL=http://backend:5000

# Expose Express frontend port
EXPOSE 3000

# Start the Express server
CMD ["node", "server.js"]
