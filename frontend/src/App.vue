<template>
  <div class="min-h-screen bg-dark-bg">
    <!-- Navigation -->
    <nav class="bg-dark-card border-b border-dark-border sticky top-0 z-50">
      <div class="max-w-7xl mx-auto px-6">
        <div class="flex items-center justify-between h-16">
          <div class="flex items-center space-x-8">
            <h1 class="text-2xl font-bold text-accent-blue">Trading Platform</h1>
            
            <div class="flex space-x-1">
              <router-link
                to="/backtest"
                class="px-4 py-2 rounded-lg font-medium transition-colors"
                :class="$route.path === '/backtest' 
                  ? 'bg-accent-blue text-white' 
                  : 'text-text-secondary hover:text-text-primary hover:bg-dark-bg'"
              >
                Backtest
              </router-link>
              
              <router-link
                to="/live"
                class="px-4 py-2 rounded-lg font-medium transition-colors"
                :class="$route.path === '/live' 
                  ? 'bg-accent-blue text-white' 
                  : 'text-text-secondary hover:text-text-primary hover:bg-dark-bg'"
              >
                Live Trading
              </router-link>
            </div>
          </div>

          <div class="flex items-center space-x-4">
            <div class="text-sm text-text-secondary">
              <span class="text-text-primary font-medium">Algorithmic Trading</span> Platform
            </div>
          </div>
        </div>
      </div>
    </nav>

    <!-- Main Content -->
    <main>
      <router-view />
    </main>

    <!-- Footer -->
    <footer class="bg-dark-card border-t border-dark-border mt-12">
      <div class="max-w-7xl mx-auto px-6 py-6">
        <div class="flex items-center justify-between">
          <p class="text-text-secondary text-sm">
            Built with Vue.js, FastAPI, and Python
          </p>
          <p class="text-text-secondary text-sm">
            Portfolio Project by Raghavendra G V
          </p>
        </div>
      </div>
    </footer>
  </div>
</template>

<script setup>
// No additional logic needed for now
</script>

<style scoped>
/* Navigation active state handled by class binding */
</style>
