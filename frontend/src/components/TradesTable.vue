<template>
  <div class="overflow-x-auto">
    <table class="w-full text-left">
      <thead>
        <tr class="border-b border-dark-border">
          <th class="py-3 px-4 text-text-secondary font-medium">Entry Date</th>
          <th class="py-3 px-4 text-text-secondary font-medium">Exit Date</th>
          <th class="py-3 px-4 text-text-secondary font-medium">Type</th>
          <th class="py-3 px-4 text-text-secondary font-medium">Entry Price</th>
          <th class="py-3 px-4 text-text-secondary font-medium">Exit Price</th>
          <th class="py-3 px-4 text-text-secondary font-medium">Return %</th>
          <th class="py-3 px-4 text-text-secondary font-medium">Profit/Loss</th>
        </tr>
      </thead>
      <tbody>
        <tr 
          v-for="(trade, index) in trades" 
          :key="index"
          class="border-b border-dark-border hover:bg-dark-bg/50 transition-colors"
        >
          <td class="py-3 px-4">{{ formatDate(trade.entry_date) }}</td>
          <td class="py-3 px-4">{{ formatDate(trade.exit_date) }}</td>
          <td class="py-3 px-4">
            <span class="px-2 py-1 rounded text-sm" :class="trade.type === 'LONG' ? 'bg-accent-green/20 text-accent-green' : 'bg-accent-red/20 text-accent-red'">
              {{ trade.type }}
            </span>
          </td>
          <td class="py-3 px-4">${{ trade.entry_price?.toFixed(2) || 'N/A' }}</td>
          <td class="py-3 px-4">${{ trade.exit_price?.toFixed(2) || 'Open' }}</td>
          <td class="py-3 px-4" :class="getReturnClass(trade.return_pct)">
            {{ trade.return_pct ? (trade.return_pct >= 0 ? '+' : '') + trade.return_pct.toFixed(2) + '%' : 'N/A' }}
          </td>
          <td class="py-3 px-4 font-semibold" :class="getProfitClass(trade.profit)">
            {{ trade.profit ? (trade.profit >= 0 ? '+$' : '-$') + Math.abs(trade.profit).toFixed(2) : 'Open' }}
          </td>
        </tr>
      </tbody>
    </table>

    <div v-if="!trades || trades.length === 0" class="text-center py-8 text-text-secondary">
      No trades executed
    </div>
  </div>
</template>

<script setup>
const props = defineProps({
  trades: {
    type: Array,
    required: true
  }
});

function formatDate(dateString) {
  if (!dateString) return 'N/A';
  const date = new Date(dateString);
  return date.toLocaleDateString('en-US', { 
    year: 'numeric', 
    month: 'short', 
    day: 'numeric' 
  });
}

function getReturnClass(returnPct) {
  if (!returnPct) return '';
  return returnPct >= 0 ? 'text-accent-green' : 'text-accent-red';
}

function getProfitClass(profit) {
  if (!profit) return '';
  return profit >= 0 ? 'text-accent-green' : 'text-accent-red';
}
</script>
