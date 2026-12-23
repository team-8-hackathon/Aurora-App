const { defineConfig, devices } = require('@playwright/test');

// Start Aurora first: KEEP=1 docker/smoke.sh <image>
module.exports = defineConfig({
  testDir: './tests',
  retries: 0,
  timeout: 15000,
  use: {
    ...devices['Desktop Chrome'],
    baseURL: process.env.BASE_URL || 'http://localhost:5001',
    trace: 'retain-on-failure',
  },
});
