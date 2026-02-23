<template>
  <div class="w-full">
    <canvas ref="chartCanvas"></canvas>
  </div>
</template>

<script setup>
import { ref, onMounted, watch } from 'vue';
import {
  Chart,
  LineController,
  LineElement,
  PointElement,
  LinearScale,
  CategoryScale,
  Title,
  Tooltip,
  Legend,
  Filler
} from 'chart.js';

Chart.register(
  LineController,
  LineElement,
  PointElement,
  LinearScale,
  CategoryScale,
  Title,
  Tooltip,
  Legend,
  Filler
);

const props = defineProps({
  data: {
    type: Array,
    required: true
  }
});

const chartCanvas = ref(null);
let chart = null;

onMounted(() => {
  createChart();
});

watch(() => props.data, () => {
  if (chart) {
    updateChart();
  }
});

function createChart() {
  if (!chartCanvas.value) return;

  const ctx = chartCanvas.value.getContext('2d');
  
  const labels = props.data.map(d => {
    if (d.date) {
      return new Date(d.date).toLocaleDateString('en-US', { month: 'short', day: 'numeric' });
    }
    return '';
  });

  const values = props.data.map(d => d.equity);

  chart = new Chart(ctx, {
    type: 'line',
    data: {
      labels: labels,
      datasets: [
        {
          label: 'Portfolio Value',
          data: values,
          borderColor: '#2196f3',
          backgroundColor: 'rgba(33, 150, 243, 0.1)',
          borderWidth: 2,
          fill: true,
          tension: 0.4,
          pointRadius: 0,
          pointHoverRadius: 5,
          pointHoverBackgroundColor: '#2196f3',
          pointHoverBorderColor: '#fff',
          pointHoverBorderWidth: 2
        }
      ]
    },
    options: {
      responsive: true,
      maintainAspectRatio: true,
      aspectRatio: 2.5,
      interaction: {
        intersect: false,
        mode: 'index'
      },
      plugins: {
        legend: {
          display: true,
          labels: {
            color: '#e4e6eb',
            font: {
              size: 12
            }
          }
        },
        tooltip: {
          backgroundColor: 'rgba(26, 30, 35, 0.95)',
          titleColor: '#e4e6eb',
          bodyColor: '#e4e6eb',
          borderColor: '#2d3139',
          borderWidth: 1,
          padding: 12,
          displayColors: false,
          callbacks: {
            label: function(context) {
              return '$' + context.parsed.y.toLocaleString(undefined, {
                minimumFractionDigits: 2,
                maximumFractionDigits: 2
              });
            }
          }
        }
      },
      scales: {
        x: {
          grid: {
            color: 'rgba(45, 49, 57, 0.5)',
            drawBorder: false
          },
          ticks: {
            color: '#9ca3af',
            maxRotation: 0,
            autoSkipPadding: 20
          }
        },
        y: {
          grid: {
            color: 'rgba(45, 49, 57, 0.5)',
            drawBorder: false
          },
          ticks: {
            color: '#9ca3af',
            callback: function(value) {
              return '$' + value.toLocaleString();
            }
          }
        }
      }
    }
  });
}

function updateChart() {
  if (!chart) return;

  const labels = props.data.map(d => {
    if (d.date) {
      return new Date(d.date).toLocaleDateString('en-US', { month: 'short', day: 'numeric' });
    }
    return '';
  });

  const values = props.data.map(d => d.equity);

  chart.data.labels = labels;
  chart.data.datasets[0].data = values;
  chart.update();
}
</script>
