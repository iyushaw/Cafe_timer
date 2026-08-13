import { defineStore } from 'pinia'
import { ref } from 'vue'

export const useCustomerStore = defineStore('customers', () => {
  const customers = ref([])
  const search = ref('')

  function seed() {
    customers.value = [
      { id: 1, name: 'Alice Johnson', email: 'alice@mail.com', sessions: 24, spent: 12750 },
      { id: 2, name: 'Bob Smith', email: 'bob@mail.com', sessions: 8, spent: 4100 },
      { id: 3, name: 'Charlie Kim', email: 'charlie@mail.com', sessions: 42, spent: 28900 },
      { id: 4, name: 'Diana Torres', email: 'diana@mail.com', sessions: 3, spent: 1500 },
      { id: 5, name: 'Eve Chen', email: 'eve@mail.com', sessions: 17, spent: 9350 },
    ]
  }

  return { customers, search, seed }
})
