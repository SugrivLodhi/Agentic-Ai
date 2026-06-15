FROM node:20-alpine

WORKDIR /app

COPY package*.json ./
RUN npm install --legacy-peer-deps

COPY . .

EXPOSE 5173

# Run Vite dev server with host binding so it's accessible from host system
CMD ["npm", "run", "dev", "--", "--host"]
