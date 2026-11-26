import { expect, test } from '@playwright/test';

test('muestra la lista de paquetes de LogiTrack Express', async ({ page }) => {
  await page.goto('/');
  await expect(page.getByText('LogiTrack Express').first()).toBeVisible();
  await expect(page.getByTestId('package-card')).toHaveCount(9);
});
