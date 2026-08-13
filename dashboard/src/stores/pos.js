import { defineStore } from 'pinia'
import { ref, computed } from 'vue'

const INVENTORY = [
  { sku: 'S1H', name: '1 Hour Session', price: 300 },
  { sku: 'S2H', name: '2 Hour Session', price: 500 },
  { sku: 'S5H', name: '5 Hour Session', price: 1000 },
  { sku: 'S10H', name: '10 Hour Session', price: 1800 },
  { sku: 'DRK', name: 'Energy Drink', price: 250 },
  { sku: 'COF', name: 'Coffee', price: 150 },
  { sku: 'SNK', name: 'Snack Pack', price: 350 },
]

export const usePosStore = defineStore('pos', () => {
  const cart = ref([])
  const products = ref(INVENTORY)

  const total = computed(() =>
    cart.value.reduce((sum, item) => sum + item.price * item.qty, 0),
  )

  function addToCart(sku) {
    const existing = cart.value.find(x => x.sku === sku)
    if (existing) {
      existing.qty++
    } else {
      const product = products.value.find(p => p.sku === sku)
      if (product) cart.value.push({ ...product, qty: 1 })
    }
  }

  function removeFromCart(sku) {
    const idx = cart.value.findIndex(x => x.sku === sku)
    if (idx !== -1) cart.value.splice(idx, 1)
  }

  function checkout() {
    cart.value = []
  }

  return { cart, products, total, addToCart, removeFromCart, checkout }
})
