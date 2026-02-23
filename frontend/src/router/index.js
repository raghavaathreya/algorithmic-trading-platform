import { createRouter, createWebHistory } from 'vue-router';
import BacktestDashboard from '../views/BacktestDashboard.vue';
import LiveTradingView from '../views/LiveTradingView.vue';

const routes = [
  {
    path: '/',
    redirect: '/backtest'
  },
  {
    path: '/backtest',
    name: 'Backtest',
    component: BacktestDashboard
  },
  {
    path: '/live',
    name: 'Live',
    component: LiveTradingView
  }
];

const router = createRouter({
  history: createWebHistory(),
  routes
});

export default router;
