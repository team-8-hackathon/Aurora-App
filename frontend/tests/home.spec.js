const { test, expect } = require('@playwright/test');

test('home page shows Aurora', async ({ page }) => {
  await page.goto('/');
  await expect(page).toHaveTitle('Aurora');
  await expect(page.getByText('Feel better with Aurora')).toBeVisible();
});

test('Learn more goes to the paused sign-up', async ({ page }) => {
  await page.goto('/');
  const paused = page
    .locator('#splash-page-top-signup')
    .getByText('Sign-ups are paused right now.');
  await expect(paused).not.toBeInViewport();
  await page.getByRole('button', { name: 'Learn more' }).click();
  await expect(paused).toBeInViewport();
});

test('admin can log in and see subscribers are off', async ({ page }) => {
  await page.goto('/admin');
  await page.getByPlaceholder('username').fill(process.env.ADMIN_USERNAME || 'owner');
  await page.getByPlaceholder('password').fill(process.env.ADMIN_PASSWORD || 'smoke-pass');
  await page.getByRole('button', { name: 'Login' }).click();
  await expect(page.getByRole('link', { name: 'Admin Dashboard' })).toBeVisible();

  await page.goto('/admin/subs');
  await expect(page.getByText('Mailchimp is not configured.')).toBeVisible();
});

test('page recovers when its script is missing during an upgrade', async ({ page }) => {
  let missing = 1;
  await page.route('**/static/js/main.*.js', (route) =>
    missing-- > 0 ? route.fulfill({ status: 404, body: '{}' }) : route.continue()
  );
  await page.goto('/');
  await expect(page.getByText('Feel better with Aurora')).toBeVisible();
});
