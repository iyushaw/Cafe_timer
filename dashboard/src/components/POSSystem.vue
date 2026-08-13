<template>
  <div class="grid grid-cols-1 lg:grid-cols-3 gap-6">
    <!-- Product grid -->
    <div class="lg:col-span-2">
      <h3 class="text-sm font-semibold mb-3 text-gray-500 uppercase tracking-wider">Products</h3>
      <div class="grid grid-cols-2 sm:grid-cols-3 gap-3">
        <button v-for="p in store.products" :key="p.sku"
          @click="store.addToCart(p.sku)"
          class="p-4 rounded-xl border text-left transition-all hover:shadow-md hover:-translate-y-0.5"
          :class="isDark ? 'border-slate-700 bg-slate-800/50 hover:border-blue-500' : 'border-gray-200 bg-white hover:border-blue-400'">
          <div class="text-sm font-semibold mb-1">{{ p.name }}</div>
          <div class="text-lg font-bold text-blue-600 dark:text-blue-400">${{ (p.price / 100).toFixed(2) }}</div>
        </button>
      </div>
    </div>

    <!-- Cart -->
    <div>
      <div class="rounded-xl border p-4" :class="isDark ? 'border-slate-700 bg-slate-800/50' : 'border-gray-200 bg-white'">
        <h3 class="text-sm font-semibold mb-3 text-gray-500 uppercase tracking-wider">Cart</h3>
        <div v-if="store.cart.length === 0" class="text-sm text-gray-400 italic py-8 text-center">Cart is empty</div>
        <div v-else class="space-y-2 mb-4">
          <div v-for="item in store.cart" :key="item.sku"
            class="flex items-center justify-between text-sm py-1.5">
            <div class="flex-1">
              <span class="font-medium">{{ item.name }}</span>
              <span class="text-gray-400 ml-1">×{{ item.qty }}</span>
            </div>
            <div class="flex items-center gap-2">
              <span class="font-mono">${{ ((item.price * item.qty) / 100).toFixed(2) }}</span>
              <button @click="store.removeFromCart(item.sku)" class="text-red-400 hover:text-red-600 text-xs">✕</button>
            </div>
          </div>
        </div>
        <div v-if="store.cart.length > 0" class="border-t pt-3" :class="isDark ? 'border-slate-700' : 'border-gray-200'">
          <div class="flex justify-between text-base font-bold mb-4">
            <span>Total</span>
            <span class="font-mono">${{ (store.total / 100).toFixed(2) }}</span>
          </div>
          <button @click="store.checkout()" class="btn-primary w-full">
            Checkout
          </button>
        </div>
      </div>
    </div>
  </div>
</template>

<script setup>
import { usePosStore } from '../stores/pos'

defineProps({
  isDark: { type: Boolean, default: true },
})

const store = usePosStore()
</script>
