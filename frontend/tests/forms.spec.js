const { test, expect } = require('@playwright/test');

// The smoke test environment has no image storage, so every upload fails.
const PNG = Buffer.from(
  'iVBORw0KGgoAAAANSUhEUgAAAAEAAAABCAYAAAAfFcSJAAAADUlEQVR42mNk+M9QDwADhgGAWjR9awAAAABJRU5ErkJggg==',
  'base64'
);
const photo = { name: 'me.png', mimeType: 'image/png', buffer: PNG };
const STORAGE_ERROR = 'The image could not be saved. Please try again.';

async function login(page) {
  await page.goto('/admin');
  await page.getByPlaceholder('username').fill(process.env.ADMIN_USERNAME || 'owner');
  await page.getByPlaceholder('password').fill(process.env.ADMIN_PASSWORD || 'smoke-pass');
  await page.getByRole('button', { name: 'Login' }).click();
  await expect(page.getByRole('link', { name: 'Admin Dashboard' })).toBeVisible();
}

async function fillTestimonial(page, file) {
  await page.goto('/testimonials/new');
  await page.getByPlaceholder('First Name').fill('Ana');
  await page.getByPlaceholder('Last Name').fill('Lee');
  await page.getByPlaceholder('Let us know what you think!').fill('Good');
  await page.locator('.test-form-stars svg, .test-form-stars i, .test-form-stars button').last().click();
  await page.locator('#img').setInputFiles(file);
}

test('testimonial form shows a failed upload and can be tried again', async ({ page }) => {
  await fillTestimonial(page, photo);
  const submit = page.getByRole('button', { name: 'Submit' });
  await submit.click();
  await expect(page.getByText(STORAGE_ERROR)).toBeVisible();

  const retry = page.waitForRequest('**/api/testimonial/new');
  await submit.click();
  await retry;
});

test('testimonial form refuses other file types and big files', async ({ page }) => {
  await fillTestimonial(page, { ...photo, name: 'me.webp', mimeType: 'image/webp' });
  await expect(page.getByText('Please choose a PNG, JPG or GIF image.')).toBeVisible();
  await page.locator('#img').setInputFiles({ ...photo, buffer: Buffer.alloc(11 * 1024 * 1024) });
  await expect(page.getByText('Images must be smaller than 10 MB.')).toBeVisible();
});

test('blog form shows a failed upload', async ({ page }) => {
  await login(page);
  await page.goto('/admin/post-blog');
  await page.locator('input[name=title]').fill('A title');
  await page.locator('select').selectOption({ index: 1 });
  await page.locator('#file-upload').setInputFiles(photo);
  await page.locator('.ProseMirror').fill('Some text');
  await page.getByRole('button', { name: 'Post Blog' }).click();
  await expect(page.getByText(STORAGE_ERROR)).toBeVisible();
});

test('splash editor keeps text that is too long', async ({ page }) => {
  await login(page);
  await page.goto('/admin/edit-splash-page');
  await page.getByRole('button', { name: 'EDIT THIS SECTION' }).first().click();
  const paragraph = page.locator('textarea[name=paragraph]');
  await paragraph.fill('x'.repeat(1001));
  await page.locator('.edit-splash-submit-button').click();
  await expect(page.getByText('Field cannot be longer than 1000 characters.')).toBeVisible();
  await expect(paragraph).toHaveValue('x'.repeat(1001));
});

test('topic form shows a rejected save', async ({ page }) => {
  await login(page);
  await page.route('**/api/topics/create', (route) =>
    route.fulfill({ status: 401, json: { errors: ['Color is not a valid hex code'] } })
  );
  await page.goto('/admin/post-topic');
  await page.locator('input[name=topic]').fill('Sleep');
  await page.getByRole('button', { name: 'Post topic' }).click();
  await expect(page.getByText('Color is not a valid hex code')).toBeVisible();
});

test('password form will not save two different passwords', async ({ page }) => {
  await login(page);
  // Answered here, so a failing run cannot change the real password
  let saves = 0;
  await page.route('**/api/auth/update-password', (route) => {
    saves += 1;
    return route.fulfill({ status: 401, json: { errors: ['Refused by the test'] } });
  });
  await page.goto('/admin/admin-info');
  await page.getByRole('button', { name: 'Update Password' }).click();
  const form = page.locator('.update-admin-form-container');
  await form.getByPlaceholder('password', { exact: true }).fill('first-one');
  await form.getByPlaceholder('confirm password').fill('second-one');
  await form.getByRole('button', { name: 'Update Password' }).click();
  await expect(form.getByText('Passwords must match')).toBeVisible();
  expect(saves).toBe(0);

  await form.getByPlaceholder('confirm password').fill('first-one');
  await form.getByRole('button', { name: 'Update Password' }).click();
  await expect(form.getByText('Refused by the test')).toBeVisible();
  expect(saves).toBe(1);
});
