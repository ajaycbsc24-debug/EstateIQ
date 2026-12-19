import { useEffect, useMemo, useState } from 'react'
import { motion } from 'framer-motion'
import {
  Search,
  RefreshCw,
  Building2,
  MapPin,
  CalendarDays,
  ArrowUpDown,
  ChevronLeft,
  ChevronRight,
  Database,
  AlertCircle,
} from 'lucide-react'
import { getTransactions } from './services/api'
import './PropertyExplorer.css'

const PAGE_SIZE = 10

const formatAED = (value) =>
  value == null
    ? '—'
    : new Intl.NumberFormat('en-AE', {
        style: 'currency',
        currency: 'AED',
        maximumFractionDigits: 0,
      }).format(value)

const formatNumber = (value) =>
  value == null
    ? '—'
    : new Intl.NumberFormat('en-US', {
        maximumFractionDigits: 1,
      }).format(value)

const formatLabel = (value) =>
  value
    ? value.replaceAll('_', ' ').replace(/\b\w/g, (letter) => letter.toUpperCase())
    : 'Not specified'

function PropertyExplorerPage() {
  const [transactions, setTransactions] = useState([])
  const [loading, setLoading] = useState(true)
  const [error, setError] = useState('')
  const [search, setSearch] = useState('')
  const [propertyType, setPropertyType] = useState('all')
  const [saleMarket, setSaleMarket] = useState('all')
  const [completion, setCompletion] = useState('all')
  const [sortBy, setSortBy] = useState('date-desc')
  const [page, setPage] = useState(1)

  const loadTransactions = async () => {
    try {
      setLoading(true)
      setError('')

      const response = await getTransactions(500, 0)
      const records = response.data?.transactions

      if (!Array.isArray(records)) {
        throw new Error('The API returned an unexpected response.')
      }

      setTransactions(records)
    } catch (err) {
      setError(
        err.response?.data?.detail ||
        err.message ||
        'Unable to load historical transactions.'
      )
    } finally {
      setLoading(false)
    }
  }

  useEffect(() => {
    loadTransactions()
  }, [])

  const filteredTransactions = useMemo(() => {
    let result = [...transactions]

    const searchTerm = search.trim().toLowerCase()

    if (searchTerm) {
      result = result.filter((item) =>
        [
          item.location_name_en,
          item.district_name_en,
          item.community_name_en,
          item.property_type,
          item.property_category,
        ]
          .filter(Boolean)
          .some((value) => value.toLowerCase().includes(searchTerm))
      )
    }

    if (propertyType !== 'all') {
      result = result.filter((item) => item.property_type === propertyType)
    }

    if (saleMarket !== 'all') {
      result = result.filter((item) => item.sale_market === saleMarket)
    }

    if (completion !== 'all') {
      result = result.filter((item) => item.completion_status === completion)
    }

    result.sort((a, b) => {
      if (sortBy === 'price-desc') {
        return (b.amount_aed || 0) - (a.amount_aed || 0)
      }

      if (sortBy === 'price-asc') {
        return (a.amount_aed || 0) - (b.amount_aed || 0)
      }

      if (sortBy === 'date-asc') {
        return new Date(a.transaction_date) - new Date(b.transaction_date)
      }

      return new Date(b.transaction_date) - new Date(a.transaction_date)
    })

    return result
  }, [transactions, search, propertyType, saleMarket, completion, sortBy])

  const totalPages = Math.max(1, Math.ceil(filteredTransactions.length / PAGE_SIZE))
  const safePage = Math.min(page, totalPages)

  const visibleTransactions = filteredTransactions.slice(
    (safePage - 1) * PAGE_SIZE,
    safePage * PAGE_SIZE
  )

  useEffect(() => {
    setPage(1)
  }, [search, propertyType, saleMarket, completion, sortBy])

  const propertyTypes = [...new Set(
    transactions.map((item) => item.property_type).filter(Boolean)
  )].sort()

  const saleMarkets = [...new Set(
    transactions.map((item) => item.sale_market).filter(Boolean)
  )].sort()

  const completionStatuses = [...new Set(
    transactions.map((item) => item.completion_status).filter(Boolean)
  )].sort()

  return (
    <motion.section
      className="explorer-page"
      initial={{ opacity: 0, y: 14 }}
      animate={{ opacity: 1, y: 0 }}
      exit={{ opacity: 0, y: -10 }}
      transition={{ duration: 0.3 }}
    >
      <div className="explorer-heading">
        <div>
          <span className="explorer-eyebrow">DUBAI REAL ESTATE DATABASE</span>
          <h1>Property Explorer</h1>
          <p>
            Explore verified records from the historical Dubai property
            transaction dataset.
          </p>
        </div>

        <button
          className="explorer-refresh"
          onClick={loadTransactions}
          disabled={loading}
        >
          <RefreshCw size={16} className={loading ? 'explorer-spinning' : ''} />
          Refresh data
        </button>
      </div>

      <div className="explorer-summary">
        <div className="explorer-summary-icon">
          <Database size={21} />
        </div>
        <div>
          <span>Historical transactions available</span>
          <strong>{loading ? 'Loading...' : transactions.length.toLocaleString()}</strong>
        </div>
        <div className="explorer-summary-note">
          <span className="explorer-live-dot" />
          Connected to EstateIQ API
        </div>
      </div>

      <div className="explorer-toolbar">
        <div className="explorer-search">
          <Search size={18} />
          <input
            type="search"
            placeholder="Search district, community or property..."
            value={search}
            onChange={(event) => setSearch(event.target.value)}
          />
        </div>

        <select
          value={propertyType}
          onChange={(event) => setPropertyType(event.target.value)}
          aria-label="Filter by property type"
        >
          <option value="all">All property types</option>
          {propertyTypes.map((type) => (
            <option key={type} value={type}>{formatLabel(type)}</option>
          ))}
        </select>

        <select
          value={saleMarket}
          onChange={(event) => setSaleMarket(event.target.value)}
          aria-label="Filter by sale market"
        >
          <option value="all">All sale markets</option>
          {saleMarkets.map((market) => (
            <option key={market} value={market}>{formatLabel(market)}</option>
          ))}
        </select>

        <select
          value={completion}
          onChange={(event) => setCompletion(event.target.value)}
          aria-label="Filter by completion status"
        >
          <option value="all">All completion statuses</option>
          {completionStatuses.map((status) => (
            <option key={status} value={status}>{formatLabel(status)}</option>
          ))}
        </select>

        <select
          value={sortBy}
          onChange={(event) => setSortBy(event.target.value)}
          aria-label="Sort transactions"
        >
          <option value="date-desc">Newest first</option>
          <option value="date-asc">Oldest first</option>
          <option value="price-desc">Highest price</option>
          <option value="price-asc">Lowest price</option>
        </select>
      </div>

      <div className="explorer-results-heading">
        <div>
          <h2>Transaction records</h2>
          <span>
            {filteredTransactions.length.toLocaleString()} matching records
          </span>
        </div>
        <div className="explorer-result-tag">
          <ArrowUpDown size={14} />
          Historical sales
        </div>
      </div>

      {loading ? (
        <div className="explorer-state">
          <RefreshCw className="explorer-spinning" size={28} />
          <strong>Loading Dubai transaction data</strong>
          <span>Connecting to the EstateIQ backend...</span>
        </div>
      ) : error ? (
        <div className="explorer-state explorer-error">
          <AlertCircle size={28} />
          <strong>Unable to load transactions</strong>
          <span>{error}</span>
          <button onClick={loadTransactions}>Try again</button>
        </div>
      ) : filteredTransactions.length === 0 ? (
        <div className="explorer-state">
          <Search size={28} />
          <strong>No matching transactions</strong>
          <span>Try changing your search or filters.</span>
        </div>
      ) : (
        <>
          <div className="explorer-table-wrap">
            <table className="explorer-table">
              <thead>
                <tr>
                  <th>Property / Location</th>
                  <th>Property type</th>
                  <th>Transaction date</th>
                  <th>Bedrooms</th>
                  <th>Built-up area</th>
                  <th>Price / sqm</th>
                  <th>Transaction value</th>
                  <th>Market</th>
                </tr>
              </thead>
              <tbody>
                {visibleTransactions.map((item) => (
                  <tr key={item.transaction_hash_id}>
                    <td>
                      <div className="explorer-property-name">
                        <Building2 size={17} />
                        <div>
                          <strong>{item.location_name_en || 'Unnamed location'}</strong>
                          <span>
                            <MapPin size={12} />
                            {item.community_name_en || item.district_name_en || 'Dubai'}
                          </span>
                          <small>{item.district_name_en || 'District unavailable'}</small>
                        </div>
                      </div>
                    </td>
                    <td>{formatLabel(item.property_type)}</td>
                    <td>
                      <span className="explorer-date">
                        <CalendarDays size={13} />
                        {item.transaction_date || '—'}
                      </span>
                    </td>
                    <td>{item.bedrooms == null ? '—' : formatNumber(item.bedrooms)}</td>
                    <td>
                      {item.built_up_area_sqm == null
                        ? '—'
                        : `${formatNumber(item.built_up_area_sqm)} m²`}
                    </td>
                    <td>{formatAED(item.amount_per_sqm_aed)}</td>
                    <td>
                      <strong className="explorer-price">
                        {formatAED(item.amount_aed)}
                      </strong>
                    </td>
                    <td>
                      <span className={`explorer-market ${item.sale_market || ''}`}>
                        {formatLabel(item.sale_market)}
                      </span>
                    </td>
                  </tr>
                ))}
              </tbody>
            </table>
          </div>

          <div className="explorer-pagination">
            <span>
              Showing {(safePage - 1) * PAGE_SIZE + 1}–
              {Math.min(safePage * PAGE_SIZE, filteredTransactions.length)} of{' '}
              {filteredTransactions.length}
            </span>

            <div>
              <button
                onClick={() => setPage((current) => Math.max(1, current - 1))}
                disabled={safePage === 1}
                aria-label="Previous page"
              >
                <ChevronLeft size={17} />
              </button>
              <span>Page {safePage} of {totalPages}</span>
              <button
                onClick={() => setPage((current) => Math.min(totalPages, current + 1))}
                disabled={safePage === totalPages}
                aria-label="Next page"
              >
                <ChevronRight size={17} />
              </button>
            </div>
          </div>
        </>
      )}

      <div className="explorer-disclaimer">
        <AlertCircle size={16} />
        <p>
          <strong>Dataset note:</strong> These records represent historical
          property sales transactions, not live property listings or current
          asking prices. Results are limited to the available 500-record
          research dataset.
        </p>
      </div>
    </motion.section>
  )
}

export default PropertyExplorerPage
