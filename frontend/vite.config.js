import { defineConfig } from "vite";
import react from "@vitejs/plugin-react";

const railwayHost = "hyundai-frontend-production-85875428.up.railway.app";

export default defineConfig({
  plugins: [react()],
  server: {
    host: "0.0.0.0",
    allowedHosts: [railwayHost],
  },
  preview: {
    host: "0.0.0.0",
    allowedHosts: [railwayHost],
  },
});
