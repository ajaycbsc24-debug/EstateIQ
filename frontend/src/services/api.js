import axios from 'axios'

const api = axios.create({
  baseURL: 'http://127.0.0.1:8000',
  timeout: 15000,
  headers: {
    'Content-Type': 'application/json',
  },
})

export const getMarketOverview = () => api.get('/analytics/overview')

export const getPropertyDistribution = () =>
  api.get('/analytics/property-distribution')

export const getTopDistricts = (limit = 10) =>
  api.get(`/analytics/top-districts?limit=${limit}`)

export const getMonthlyTrends = () =>
  api.get('/analytics/monthly-trends')

export const getDataQuality = () =>
  api.get('/analytics/data-quality')

export const getPredictionHistory = (limit = 20) =>
  api.get(`/predictions/history?limit=${limit}`)

export const getTransactions = (limit = 500, offset = 0) =>
  api.get(`/analytics/transactions?limit=${limit}&offset=${offset}`)

export default api
