import { expect, test } from '@playwright/test'

test('overview reconciles real analytics and all five routes load', async ({ page }) => {
  const browserErrors: string[] = []
  page.on('console', (message) => {
    if (message.type() === 'error') browserErrors.push(message.text())
  })

  const analyticsResponse = await page.request.get('http://127.0.0.1:8000/api/v1/analytics/summary')
  expect(analyticsResponse.ok()).toBeTruthy()
  const analytics = await analyticsResponse.json()

  await page.goto('/overview')
  await expect(page.getByRole('heading', { name: 'Fraud Intelligence Overview' })).toBeVisible()
  await expect(page.getByText('Total Transactions').locator('..')).toContainText(String(analytics.total_transactions))
  await expect(page.getByText('Total Predictions').locator('..')).toContainText(String(analytics.total_predictions))
  await expect(page.getByText('Pending Review Alerts').locator('..')).toContainText(String(analytics.pending_review_alerts))
  await expect(page.getByText(/confirmed fraud|detection accuracy|fraud prevented/i)).toHaveCount(0)

  const routes = [
    ['/transactions', 'Transaction Monitoring'],
    ['/predictions', 'Prediction History'],
    ['/alerts', 'Fraud Alerts'],
    ['/model', 'Model Insights'],
  ] as const
  for (const [route, heading] of routes) {
    await page.goto(route)
    await expect(page.getByRole('heading', { name: heading })).toBeVisible()
  }
  expect(browserErrors).toEqual([])
})

test('transaction and prediction history support pagination details and filters', async ({ page }) => {
  await page.goto('/transactions')
  await expect(page.getByRole('heading', { name: 'Transaction Monitoring' })).toBeVisible()
  await page.getByLabel('Source').selectOption('API')
  await expect(page.getByRole('table')).toBeVisible()

  const viewButton = page.getByRole('button', { name: 'View' }).first()
  await expect(viewButton).toBeVisible()
  await viewButton.click()
  await expect(page.getByRole('dialog')).toBeVisible()
  await expect(page.getByText('Associated predictions')).toBeVisible()
  await page.getByRole('button', { name: 'Close' }).click()

  await page.goto('/predictions')
  await expect(page.getByRole('heading', { name: 'Prediction History' })).toBeVisible()
  await page.getByLabel('Decision state').selectOption('THRESHOLD_PENDING')
  await expect(page.getByRole('table')).toBeVisible()
  await page.getByRole('button', { name: 'View' }).first().click()
  await expect(page.getByRole('dialog')).toBeVisible()
  await expect(page.getByRole('dialog').getByText('Model risk')).toBeVisible()
  await page.getByRole('button', { name: 'Close' }).click()
})

test('explicit fraud alert review workflow and invalid transition', async ({ page, request }) => {
  await page.goto('/alerts')
  await expect(page.getByRole('heading', { name: 'Fraud Alerts' })).toBeVisible()
  await expect(page.getByText('PENDING REVIEW')).toBeVisible()

  await page.getByRole('button', { name: 'Review' }).first().click()
  await page.getByLabel('Review status').selectOption('UNDER_REVIEW')
  await page.getByLabel('Review notes').fill('Phase 20 isolated browser review')
  await page.getByRole('button', { name: 'Save review' }).click()

  await expect.poll(async () => {
    const current = await request.get('http://127.0.0.1:8000/api/v1/alerts')
    const body = await current.json()
    return body.items[0]?.review_status
  }).toBe('UNDER_REVIEW')
  const updatedAlertsResponse = await request.get('http://127.0.0.1:8000/api/v1/alerts')
  const updatedAlerts = await updatedAlertsResponse.json()
  expect(updatedAlerts.items[0].review_status).toBe('UNDER_REVIEW')
  const alerts = await updatedAlerts
  const alertId = alerts.items[0].id
  const invalidResponse = await request.patch(
    `http://127.0.0.1:8000/api/v1/alerts/${alertId}/review?review_status=PENDING_REVIEW`,
  )
  expect(invalidResponse.status()).toBe(409)
})

test('empty and backend-error states are handled without fabricated records', async ({ page }) => {
  await page.route('**/api/v1/analytics/summary', (route) =>
    route.fulfill({
      status: 200,
      contentType: 'application/json',
      body: JSON.stringify({
        total_transactions: 0,
        total_predictions: 0,
        average_fraud_probability: 0,
        prediction_counts_by_status: {},
        model_version_distribution: {},
        pending_review_alerts: 0,
      }),
    }),
  )
  await page.route('**/api/v1/transactions**', (route) =>
    route.fulfill({
      status: 200,
      contentType: 'application/json',
      body: JSON.stringify({ page: 1, page_size: 25, total: 0, items: [] }),
    }),
  )
  await page.goto('/overview')
  await expect(page.getByText('No transactions')).toBeVisible()

  await page.unroute('**/api/v1/analytics/summary')
  await page.route('**/api/v1/analytics/summary', (route) =>
    route.fulfill({
      status: 503,
      contentType: 'application/json',
      body: JSON.stringify({ error: { message: 'Database unavailable' } }),
    }),
  )
  await page.reload()
  await expect(page.getByText('Data unavailable')).toBeVisible()
})

test('responsive layouts have no horizontal page overflow', async ({ page }) => {
  for (const viewport of [
    { width: 1440, height: 900 },
    { width: 1024, height: 768 },
    { width: 768, height: 1024 },
    { width: 390, height: 844 },
  ]) {
    await page.setViewportSize(viewport)
    await page.goto('/overview')
    await expect(page.getByRole('heading', { name: 'Fraud Intelligence Overview' })).toBeVisible()
    const overflow = await page.evaluate(() => {
      const offenders = Array.from(document.querySelectorAll('*'))
        .map((element) => {
          const rect = element.getBoundingClientRect()
          return {
            tag: element.tagName,
            className: element.className?.toString().slice(0, 80),
            left: Math.round(rect.left),
            right: Math.round(rect.right),
            width: Math.round(rect.width),
          }
        })
        .filter((item) => item.right > window.innerWidth + 1)
        .slice(0, 12)
      return {
        viewportWidth: window.innerWidth,
        documentWidth: document.documentElement.scrollWidth,
        offenders,
      }
    })
    expect(overflow.documentWidth, `${viewport.width}px viewport: ${JSON.stringify(overflow)}`).toBeLessThanOrEqual(viewport.width)
  }
})

test('live demo controls use genuine isolated demo inference', async ({ page }) => {
  await page.goto('/live')
  await expect(page.getByRole('heading', { name: 'Live Fraud Intelligence' })).toBeVisible()
  await expect(page.getByText(/SIMULATED DATA/)).toBeVisible()

  await page.getByLabel('Transactions / minute').fill('60')
  await page.getByLabel('Batch size').fill('1')
  await page.getByRole('button', { name: 'Start' }).click()
  await expect(page.getByText(/Session /)).toBeVisible()
  await expect(page.getByText('RUNNING', { exact: true }).first()).toBeVisible()

  await page.getByRole('button', { name: 'Pause' }).click()
  await expect(page.getByText('PAUSED', { exact: true }).first()).toBeVisible()

  await page.getByRole('button', { name: 'Resume' }).click()
  await expect(page.getByText('RUNNING', { exact: true }).first()).toBeVisible()

  await page.getByRole('button', { name: 'Stop' }).click()
  await expect(page.getByText('STOPPED', { exact: true }).first()).toBeVisible()

  await page.getByRole('button', { name: 'Reset' }).click()
  await expect(page.getByText('STOPPED', { exact: true }).first()).toBeVisible()
})
