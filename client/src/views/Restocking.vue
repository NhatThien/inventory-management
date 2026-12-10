<template>
  <div class="restocking">
    <div class="page-header">
      <h2>{{ t('restocking.title') }}</h2>
      <p>{{ t('restocking.description') }}</p>
    </div>

    <div class="card budget-card">
      <div class="budget-row">
        <label for="budget-slider" class="budget-label">{{ t('restocking.budget') }}</label>
        <span class="budget-value">{{ formatMoney(budget, 0) }}</span>
      </div>
      <input
        id="budget-slider"
        v-model.number="budget"
        class="budget-slider"
        type="range"
        min="0"
        max="100000"
        step="1000"
        @change="scheduleLoad"
      />
    </div>

    <div v-if="orderSuccess" class="notice success-notice" role="status">
      <strong>{{ t('restocking.orderSuccess', { orderNumber: orderSuccess.orderNumber }) }}</strong>
      <span v-if="orderSuccess.deliveryText"> {{ orderSuccess.deliveryText }}</span>
    </div>
    <div v-if="orderError" class="error" role="alert">{{ orderError }}</div>

    <div v-if="loading" class="loading">{{ t('common.loading') }}</div>
    <div v-else-if="error" class="error">{{ error }}</div>
    <div v-else>
      <div class="summary-grid">
        <div class="stat-card info">
          <div class="stat-label">{{ t('restocking.totalCost') }}</div>
          <div class="stat-value">{{ formatMoney(totalCost, 2) }}</div>
        </div>
        <div class="stat-card success">
          <div class="stat-label">{{ t('restocking.remainingBudget') }}</div>
          <div class="stat-value">{{ formatMoney(remainingBudget, 2) }}</div>
        </div>
      </div>

      <div class="card">
        <div class="card-header header-row">
          <h3 class="card-title">{{ t('restocking.recommendedItems') }} ({{ items.length }})</h3>
          <button
            type="button"
            class="place-order-btn"
            :disabled="items.length === 0 || submitting"
            @click="placeOrder"
          >
            {{ submitting ? t('restocking.placing') : t('restocking.placeOrder') }}
          </button>
        </div>

        <div v-if="items.length === 0" class="empty-state">{{ t('restocking.empty') }}</div>
        <div v-else class="table-container">
          <table>
            <thead>
              <tr>
                <th>{{ t('restocking.table.sku') }}</th>
                <th>{{ t('restocking.table.name') }}</th>
                <th class="num">{{ t('restocking.table.onHand') }}</th>
                <th class="num">{{ t('restocking.table.forecast') }}</th>
                <th class="num">{{ t('restocking.table.shortfall') }}</th>
                <th class="num">{{ t('restocking.table.unitCost') }}</th>
                <th class="num">{{ t('restocking.table.lineCost') }}</th>
              </tr>
            </thead>
            <tbody>
              <tr v-for="item in items" :key="item.sku">
                <td><strong>{{ item.sku }}</strong></td>
                <td>{{ item.name }}</td>
                <td class="num">{{ item.quantity_on_hand.toLocaleString() }}</td>
                <td class="num">{{ item.forecasted_demand.toLocaleString() }}</td>
                <td class="num">{{ item.shortfall.toLocaleString() }}</td>
                <td class="num">{{ formatMoney(item.unit_cost, 2) }}</td>
                <td class="num"><strong>{{ formatMoney(item.line_cost, 2) }}</strong></td>
              </tr>
            </tbody>
          </table>
        </div>
      </div>
    </div>
  </div>
</template>

<script>
import { ref, computed, onMounted, onBeforeUnmount } from 'vue'
import { api } from '../api'
import { useI18n } from '../composables/useI18n'
import { formatCurrencyWithDecimals } from '../utils/currency'

const DEBOUNCE_MS = 300

export default {
  name: 'Restocking',
  setup() {
    const { t, currentLocale } = useI18n()

    const budget = ref(25000)
    const loading = ref(true)
    const error = ref(null)
    const submitting = ref(false)
    const orderError = ref(null)
    const orderSuccess = ref(null)
    const recommendation = ref(null)

    // Derived from the last successful response
    const items = computed(() => recommendation.value?.items ?? [])
    const totalCost = computed(() => recommendation.value?.total_cost ?? 0)
    const remainingBudget = computed(() => recommendation.value?.remaining_budget ?? 0)

    // Restocking amounts are USD-denominated by the backend; always show USD
    const formatMoney = (amount, decimals) => {
      const value = Number(amount)
      return formatCurrencyWithDecimals(Number.isFinite(value) ? value : 0, 'USD', decimals)
    }

    const formatDate = (dateString) => {
      const date = new Date(dateString)
      if (isNaN(date.getTime())) return null
      const locale = currentLocale.value === 'ja' ? 'ja-JP' : 'en-US'
      return date.toLocaleDateString(locale, { year: 'numeric', month: 'short', day: 'numeric' })
    }

    // Guards against out-of-order responses: only the latest request may write state
    let requestId = 0
    let debounceTimer = null

    const loadRecommendations = async ({ keepNotice = false } = {}) => {
      const myId = ++requestId
      loading.value = true
      error.value = null
      if (!keepNotice) {
        orderSuccess.value = null
        orderError.value = null
      }
      try {
        const data = await api.getRestockingRecommendations(budget.value)
        if (myId !== requestId) return
        recommendation.value = data
      } catch (err) {
        if (myId !== requestId) return
        console.error('Failed to load recommendations:', err)
        recommendation.value = null
        error.value = t('restocking.loadError') + ': ' + (err.response?.data?.detail || err.message)
      } finally {
        if (myId === requestId) loading.value = false
      }
    }

    const scheduleLoad = () => {
      // Hide the stale list and Place Order button until the new budget loads
      loading.value = true
      clearTimeout(debounceTimer)
      debounceTimer = setTimeout(loadRecommendations, DEBOUNCE_MS)
    }

    const placeOrder = async () => {
      if (items.value.length === 0 || submitting.value) return
      // Cancel any pending reload so it cannot wipe the success notice
      clearTimeout(debounceTimer)
      submitting.value = true
      orderError.value = null
      orderSuccess.value = null
      try {
        const payload = items.value.map(item => ({ sku: item.sku, quantity: item.shortfall }))
        const order = await api.placeRestockingOrder(payload)
        const dateText = formatDate(order.expected_delivery)
        const days = order.lead_time_days
        orderSuccess.value = {
          orderNumber: order.order_number,
          deliveryText: dateText
            ? t('restocking.deliveryInfo', { date: dateText, days: days ?? '-' })
            : ''
        }
        await loadRecommendations({ keepNotice: true })
      } catch (err) {
        console.error('Failed to place restocking order:', err)
        orderError.value = t('restocking.orderError') + ': ' + (err.response?.data?.detail || err.message)
      } finally {
        submitting.value = false
      }
    }

    onMounted(() => loadRecommendations())
    onBeforeUnmount(() => clearTimeout(debounceTimer))

    return {
      t,
      budget,
      loading,
      error,
      submitting,
      orderError,
      orderSuccess,
      items,
      totalCost,
      remainingBudget,
      formatMoney,
      scheduleLoad,
      placeOrder
    }
  }
}
</script>

<style scoped>
.budget-card {
  margin-bottom: var(--space-6);
}

.budget-row {
  display: flex;
  justify-content: space-between;
  align-items: baseline;
  gap: var(--space-4);
  margin-bottom: var(--space-3);
}

.budget-label {
  color: var(--color-text-muted);
  font-size: var(--text-xs);
  font-weight: 600;
  text-transform: uppercase;
  letter-spacing: 0.04em;
}

.budget-value {
  font-size: var(--text-xl);
  font-weight: 700;
  color: var(--color-text);
  font-variant-numeric: tabular-nums;
}

.budget-slider {
  width: 100%;
  accent-color: var(--color-accent);
}

.summary-grid {
  display: grid;
  grid-template-columns: repeat(auto-fit, minmax(min(100%, 14rem), 1fr));
  gap: var(--space-4);
  margin-bottom: var(--space-6);
}

.header-row {
  flex-wrap: wrap;
}

.place-order-btn {
  background: var(--color-accent);
  color: var(--color-surface);
  border: none;
  border-radius: var(--radius-sm);
  height: var(--control-height);
  padding: 0 var(--space-5);
  font-size: var(--text-sm);
  font-weight: 600;
  cursor: pointer;
  transition: background-color var(--transition);
}

.place-order-btn:hover:not(:disabled) {
  background: var(--color-accent-hover);
}

.place-order-btn:disabled {
  background: var(--color-border-strong);
  cursor: not-allowed;
}

.notice {
  padding: var(--space-3) var(--space-4);
  border-radius: var(--radius-md);
  margin-bottom: var(--space-6);
  font-size: var(--text-sm);
}

.success-notice {
  background: var(--color-success-soft);
  border: 1px solid var(--color-success);
  color: var(--color-success-text);
}

.empty-state {
  padding: var(--space-8) var(--space-4);
  text-align: center;
  color: var(--color-text-muted);
}

.num {
  text-align: right;
  white-space: nowrap;
}

.error {
  margin-bottom: var(--space-6);
}
</style>
