
import { useCallback, useEffect, useState } from 'react'
import { motion, AnimatePresence } from 'framer-motion'
import {
  LayoutDashboard,
  Building2,
  BrainCircuit,
  ChartNoAxesCombined,
  History,
  MapPinned,
  Settings,
  Search,
  Bell,
  ChevronDown,
  ArrowUpRight,
  Activity,
  Sparkles,
  Database,
  ShieldCheck,
  Menu,
  X,
  Clock3,
  Globe2,
  Command,
  CircleHelp,
  TrendingUp,
  BarChart3,
  PieChart as PieIcon,
  RefreshCw,
} from 'lucide-react'

import {
  ResponsiveContainer,
  AreaChart,
  Area,
  CartesianGrid,
  XAxis,
  YAxis,
  Tooltip,
  PieChart,
  Pie,
  Cell,
  Legend,
  BarChart,
  Bar,
} from 'recharts'

import {
  getMarketOverview,
  getMonthlyTrends,
  getDataQuality,
  getPropertyDistribution,
  getTopDistricts,
} from './services/api'

import './App.css'
import PropertyExplorerPage from './PropertyExplorerPage'
import DubaiMapPage from './DubaiMapPage'
const CHART_COLORS = [
  '#35d5f5',
  '#9275ff',
  '#f5bd61',
  '#4dd6a4',
  '#ff7b9c',
  '#6b9cff',
  '#c084fc',
  '#fb923c',
  '#67e8f9',
  '#a3e635',
]

// Supports both direct arrays and API responses wrapped in { value: [] }.
const extractArray = (response) => {
  const data = response?.data ?? response

  if (Array.isArray(data)) return data
  if (Array.isArray(data?.value)) return data.value
  if (Array.isArray(data?.data)) return data.data

  return []
}

const navigation = [
  {
    label: 'WORKSPACE',
    items: [
      { name: 'Overview', icon: LayoutDashboard },
      { name: 'Market Intelligence', icon: ChartNoAxesCombined },
      { name: 'Property Explorer', icon: Building2 },
      { name: 'Dubai Map', icon: MapPinned },
    ],
  },
  {
    label: 'AI INTELLIGENCE',
    items: [
      { name: 'Price Prediction', icon: BrainCircuit },
      { name: 'Prediction History', icon: History },
    ],
  },
]

const formatNumber = (value) =>
  Number(value || 0).toLocaleString('en-US', {
    maximumFractionDigits: 0,
  })

const formatAED = (value) =>
  `AED ${Number(value || 0).toLocaleString('en-US', {
    maximumFractionDigits: 0,
  })}`

const formatCompactAED = (value) => {
  const number = Number(value || 0)

  if (number >= 1_000_000_000) {
    return `AED ${(number / 1_000_000_000).toFixed(2)}B`
  }

  if (number >= 1_000_000) {
    return `AED ${(number / 1_000_000).toFixed(2)}M`
  }

  return formatAED(number)
}

const formatPropertyType = (value) =>
  String(value || '')
    .replaceAll('_', ' ')
    .replace(/\b\w/g, (letter) => letter.toUpperCase())

function Sidebar({
  activePage,
  setActivePage,
  mobileOpen,
  setMobileOpen,
  apiOnline,
}) {
  return (
    <>
      {mobileOpen && (
        <button
          className="sidebar-overlay"
          onClick={() => setMobileOpen(false)}
          aria-label="Close navigation"
        />
      )}

      <aside className={`sidebar ${mobileOpen ? 'sidebar-open' : ''}`}>
        <div className="brand">
          <div className="brand-symbol">
            <Building2 size={23} strokeWidth={1.8} />
            <span />
          </div>

          <div>
            <div className="brand-name">
              ESTATE<span>IQ</span>
            </div>
            <div className="brand-caption">
              REAL ESTATE INTELLIGENCE
            </div>
          </div>

          <button
            className="mobile-close"
            onClick={() => setMobileOpen(false)}
            aria-label="Close sidebar"
          >
            <X size={19} />
          </button>
        </div>

        <div className="workspace-selector">
          <div className="workspace-icon">
            <Globe2 size={17} />
          </div>
          <div className="workspace-copy">
            <span>WORKSPACE</span>
            <strong>Dubai Market</strong>
          </div>
          <ChevronDown size={15} className="workspace-chevron" />
        </div>

        <nav className="navigation">
          {navigation.map((group) => (
            <div className="nav-group" key={group.label}>
              <div className="nav-label">{group.label}</div>

              {group.items.map((item) => {
                const Icon = item.icon
                const active = activePage === item.name

                return (
                  <button
                    key={item.name}
                    className={`nav-item ${active ? 'nav-active' : ''}`}
                    onClick={() => {
                      setActivePage(item.name)
                      setMobileOpen(false)
                    }}
                  >
                    <Icon size={18} strokeWidth={1.8} />
                    <span>{item.name}</span>
                    {active && <span className="active-indicator" />}
                  </button>
                )
              })}
            </div>
          ))}
        </nav>

        <div className="sidebar-bottom">
          <div className="sidebar-status">
            <div className="status-heading">
              <span className="status-dot" />
              SYSTEM OVERVIEW
            </div>

            <div className="status-row">
              <span>Frontend</span>
              <span className="status-ready">Online</span>
            </div>

            <div className="status-row">
              <span>Backend API</span>
              <span className={apiOnline ? 'status-ready' : 'status-pending'}>
                {apiOnline ? 'Connected' : 'Offline'}
              </span>
            </div>

            <div className="status-row">
              <span>ML Pipeline</span>
              <span className="status-pending">Experimental</span>
            </div>
          </div>

          <button
            className={`nav-item ${activePage === 'Settings' ? 'nav-active' : ''}`}
            onClick={() => {
              setActivePage('Settings')
              setMobileOpen(false)
            }}
          >
            <Settings size={18} />
            <span>Settings</span>
          </button>

          <div className="sidebar-footer">
            <div className="avatar">EI</div>
            <div className="profile-copy">
              <strong>EstateIQ Workspace</strong>
              <span>Dubai · UAE</span>
            </div>
            <CircleHelp size={17} className="help-icon" />
          </div>
        </div>
      </aside>
    </>
  )
}

function Topbar({ activePage, setMobileOpen }) {
  return (
    <header className="topbar">
      <div className="topbar-left">
        <button
          className="mobile-menu"
          onClick={() => setMobileOpen(true)}
          aria-label="Open navigation"
        >
          <Menu size={21} />
        </button>

        <div className="breadcrumb">
          <span>Workspace</span>
          <span className="breadcrumb-slash">/</span>
          <strong>{activePage}</strong>
        </div>
      </div>

      <div className="topbar-actions">
        <div className="search-box">
          <Search size={16} />
          <span>Search intelligence...</span>
          <kbd><Command size={11} /> K</kbd>
        </div>

        <button
          className="icon-button notification-button"
          aria-label="Notifications"
        >
          <Bell size={18} />
          <span className="notification-dot" />
        </button>

        <div className="topbar-divider" />

        <button className="region-selector">
          <span className="uae-flag">🇦🇪</span>
          <span>Dubai, UAE</span>
          <ChevronDown size={14} />
        </button>
      </div>
    </header>
  )
}

function SectionHeading({ eyebrow, title, description, children }) {
  return (
    <div className="section-heading">
      <div>
        <div className="eyebrow">{eyebrow}</div>
        <h1>{title}</h1>
        <p>{description}</p>
      </div>

      {children && (
        <div className="heading-actions">{children}</div>
      )}
    </div>
  )
}

function MetricCard({ metric, index }) {
  const Icon = metric.icon

  return (
    <motion.div
      className="metric-card"
      initial={{ opacity: 0, y: 16 }}
      animate={{ opacity: 1, y: 0 }}
      transition={{ duration: 0.35, delay: index * 0.08 }}
    >
      <div className="metric-top">
        <div className="metric-label">{metric.label}</div>
        <div className={`metric-icon metric-${metric.color}`}>
          <Icon size={19} />
        </div>
      </div>

      <div
        className={`metric-value ${
          metric.value === 'Experimental' ? 'metric-status-value' : ''
        }`}
      >
        {metric.value}
      </div>

      <div className="metric-bottom">
        <span className="metric-description">{metric.detail}</span>
      </div>
    </motion.div>
  )
}

function MarketChartPanel({ monthlyData, loading }) {
  return (
    <div className="panel chart-panel">
      <div className="panel-header">
        <div>
          <div className="panel-title">Market performance</div>
          <div className="panel-subtitle">
            Monthly Dubai property transactions
          </div>
        </div>

        <div className="period-selector">
          All data <ChevronDown size={14} />
        </div>
      </div>

      {loading ? (
        <div className="chart-empty">
          <Activity size={25} />
          <strong>Loading market analytics...</strong>
        </div>
      ) : monthlyData.length > 0 ? (
        <div className="chart-container">
          <ResponsiveContainer width="100%" height={280}>
            <AreaChart
              data={monthlyData}
              margin={{ top: 15, right: 8, left: -15, bottom: 0 }}
            >
              <defs>
                <linearGradient
                  id="transactionGradient"
                  x1="0"
                  y1="0"
                  x2="0"
                  y2="1"
                >
                  <stop offset="0%" stopColor="#35d5f5" stopOpacity={0.35} />
                  <stop offset="95%" stopColor="#35d5f5" stopOpacity={0.01} />
                </linearGradient>
              </defs>

              <CartesianGrid
                stroke="rgba(150, 180, 210, 0.10)"
                vertical={false}
              />

              <XAxis
                dataKey="month"
                tick={{ fill: '#8291a7', fontSize: 10 }}
                axisLine={false}
                tickLine={false}
                minTickGap={30}
              />

              <YAxis
                tick={{ fill: '#8291a7', fontSize: 10 }}
                axisLine={false}
                tickLine={false}
                allowDecimals={false}
              />

              <Tooltip
                contentStyle={{
                  background: '#111b2e',
                  border: '1px solid rgba(53, 213, 245, 0.25)',
                  borderRadius: '10px',
                  color: '#ffffff',
                }}
                formatter={(value) => [value, 'Transactions']}
                labelStyle={{ color: '#35d5f5' }}
              />

              <Area
                type="monotone"
                dataKey="transactions"
                stroke="#35d5f5"
                strokeWidth={2.5}
                fill="url(#transactionGradient)"
                activeDot={{ r: 5, fill: '#35d5f5' }}
              />
            </AreaChart>
          </ResponsiveContainer>

          <div className="chart-footnote">
            Monthly transaction counts in the available 500-record dataset.
            This sample does not represent the complete Dubai market.
          </div>
        </div>
      ) : (
        <div className="chart-empty">
          <div className="chart-empty-icon">
            <ChartNoAxesCombined size={27} />
          </div>
          <strong>Market data unavailable</strong>
          <p>
            Monthly transaction analytics could not be loaded.
            Check the backend connection.
          </p>
        </div>
      )}
    </div>
  )
}

function IntelligencePanel({ setActivePage }) {
  return (
    <div className="panel intelligence-panel">
      <div className="intelligence-heading">
        <div className="ai-icon">
          <BrainCircuit size={21} />
        </div>

        <div>
          <div className="panel-title">AI Property Intelligence</div>
          <div className="panel-subtitle">
            Machine learning powered insights
          </div>
        </div>

        <span className="experimental-tag">EXPERIMENTAL</span>
      </div>

      <div className="intelligence-visual">
        <div className="orbital orbital-one" />
        <div className="orbital orbital-two" />
        <div className="orbital-core">
          <Sparkles size={28} />
        </div>
        <div className="orbital-caption">ESTATEIQ ENGINE</div>
      </div>

      <h3>Understand property value with AI.</h3>
      <p>
        Explore the experimental machine learning prediction pipeline
        developed using Dubai real estate transaction data.
      </p>

      <button
        className="primary-button intelligence-button"
        onClick={() => setActivePage('Price Prediction')}
      >
        Explore price prediction
        <ArrowUpRight size={17} />
      </button>

      <div className="intelligence-disclaimer">
        <ShieldCheck size={14} />
        Experimental estimates · Not financial advice
      </div>
    </div>
  )
}

function DataIntegrityPanel({ dataQuality, apiOnline }) {
  const validationReady = dataQuality?.status === 'All checks passed'

  return (
    <div className="panel integrity-panel">
      <div className="panel-header">
        <div>
          <div className="panel-title">Data intelligence</div>
          <div className="panel-subtitle">
            Platform data infrastructure
          </div>
        </div>
        <Database size={19} className="subtle-icon" />
      </div>

      <div className="integrity-item">
        <div className="integrity-icon cyan-soft">
          <Database size={17} />
        </div>

        <div className="integrity-copy">
          <strong>Transaction database</strong>
          <span>SQLite · FastAPI backend</span>
        </div>

        <span className={`small-status ${apiOnline ? 'ready' : 'pending'}`}>
          {apiOnline ? 'Connected' : 'Offline'}
        </span>
      </div>

      <div className="integrity-item">
        <div className="integrity-icon violet-soft">
          <BrainCircuit size={17} />
        </div>

        <div className="integrity-copy">
          <strong>Prediction pipeline</strong>
          <span>Random Forest · Experimental</span>
        </div>

        <span className="small-status experimental">
          Experimental
        </span>
      </div>

      <div className="integrity-item">
        <div className="integrity-icon gold-soft">
          <ShieldCheck size={17} />
        </div>

        <div className="integrity-copy">
          <strong>Data validation</strong>
          <span>
            {dataQuality
              ? `${dataQuality.total_flagged_checks} flagged checks`
              : 'Waiting for validation data'}
          </span>
        </div>

        <span className={`small-status ${validationReady ? 'ready' : 'pending'}`}>
          {validationReady ? 'Passed' : 'Pending'}
        </span>
      </div>
    </div>
  )
}

function Overview({ setActivePage, setApiOnline }) {
  const [overview, setOverview] = useState(null)
  const [monthlyData, setMonthlyData] = useState([])
  const [dataQuality, setDataQuality] = useState(null)
  const [loading, setLoading] = useState(true)
  const [error, setError] = useState('')

  useEffect(() => {
    let cancelled = false

    async function loadDashboard() {
      setLoading(true)
      setError('')

      try {
        const [overviewResponse, trendsResponse, qualityResponse] =
          await Promise.all([
            getMarketOverview(),
            getMonthlyTrends(),
            getDataQuality(),
          ])

        if (cancelled) return

        setOverview(overviewResponse.data)
        setMonthlyData(extractArray(trendsResponse))
        setDataQuality(qualityResponse.data)
        setApiOnline(true)
      } catch (err) {
        if (cancelled) return

        console.error('EstateIQ dashboard API error:', err)
        setApiOnline(false)
        setError(
          'Unable to retrieve analytics. Make sure the EstateIQ FastAPI backend is running.'
        )
      } finally {
        if (!cancelled) {
          setLoading(false)
        }
      }
    }

    loadDashboard()

    return () => {
      cancelled = true
    }
  }, [setApiOnline])

  const metrics = [
    {
      label: 'TRANSACTIONS ANALYSED',
      value: overview ? formatNumber(overview.valid_transactions) : '—',
      detail: overview ? 'Available dataset records' : 'Awaiting backend data',
      icon: Database,
      color: 'cyan',
    },
    {
      label: 'AVERAGE PROPERTY VALUE',
      value: overview ? formatCompactAED(overview.average_price_aed) : '—',
      detail: overview ? 'Average transaction price' : 'AED · Awaiting backend data',
      icon: Building2,
      color: 'violet',
    },
    {
      label: 'TOTAL TRANSACTION VALUE',
      value: overview ? formatCompactAED(overview.total_transaction_value_aed) : '—',
      detail: overview ? 'Combined sample transaction value' : 'Awaiting backend data',
      icon: Activity,
      color: 'gold',
    },
    {
      label: 'MODEL STATUS',
      value: 'Experimental',
      detail: 'Further validation required',
      icon: BrainCircuit,
      color: 'green',
    },
  ]

  return (
    <motion.div
      className="page-content"
      initial={{ opacity: 0 }}
      animate={{ opacity: 1 }}
      transition={{ duration: 0.3 }}
    >
      <SectionHeading
        eyebrow="DUBAI REAL ESTATE · INTELLIGENCE PLATFORM"
        title={<>See the market <span className="gradient-text">differently.</span></>}
        description="Your central workspace for Dubai property analytics, market intelligence and AI-powered valuation."
      >
        <div className="live-indicator">
          <span />
          {loading
            ? 'CONNECTING TO PLATFORM'
            : error
              ? 'CONNECTION ISSUE'
              : 'PLATFORM ONLINE'}
        </div>
      </SectionHeading>

      {error && (
        <div className="api-error-banner">
          <Activity size={17} />
          {error}
        </div>
      )}

      <div className="welcome-banner">
        <div className="welcome-decoration">
          <div className="welcome-grid" />
          <div className="welcome-glow" />

          <div className="welcome-content">
            <div className="welcome-tag">
              <Sparkles size={13} />
              THE FUTURE OF PROPERTY INTELLIGENCE
            </div>

            <h2>
              Dubai real estate.<br />
              Powered by intelligence.
            </h2>

            <p>
              Transform property transaction data into meaningful
              insights with data science and machine learning.
            </p>

            <button
              className="welcome-button"
              onClick={() => setActivePage('Market Intelligence')}
            >
              Explore intelligence <ArrowUpRight size={16} />
            </button>
          </div>

          <div className="welcome-side-label">DXB · 01</div>
        </div>
      </div>

      <div className="metrics-heading">
        <div>
          <h2>Market overview</h2>
          <p>Key indicators from the EstateIQ data platform</p>
        </div>

        <div className="updated-label">
          <Clock3 size={14} />
          {loading
            ? 'Loading live data'
            : overview
              ? 'Data loaded from API'
              : 'Waiting for live data'}
        </div>
      </div>

      <div className="metrics-grid">
        {metrics.map((metric, index) => (
          <MetricCard
            key={metric.label}
            metric={metric}
            index={index}
          />
        ))}
      </div>

      <div className="dashboard-grid">
        <MarketChartPanel
          monthlyData={monthlyData}
          loading={loading}
        />

        <IntelligencePanel setActivePage={setActivePage} />
      </div>

      <div className="bottom-grid">
        <DataIntegrityPanel
          dataQuality={dataQuality}
          apiOnline={!loading && !error}
        />

        <div className="panel explore-panel">
          <div className="explore-top">
            <div className="explore-icon">
              <MapPinned size={21} />
            </div>
            <span className="explore-tag">COMING NEXT</span>
          </div>

          <h3>Explore Dubai's property landscape.</h3>

          <p>
            Discover property activity and geographic patterns
            across Dubai communities.
          </p>

          <button
            className="text-button"
            onClick={() => setActivePage('Dubai Map')}
          >
            Explore Dubai map <ArrowUpRight size={16} />
          </button>
        </div>
      </div>

      {overview?.dataset_scope && (
        <div className="dataset-disclaimer">
          <strong>Dataset scope:</strong> {overview.dataset_scope}
        </div>
      )}

      <footer className="dashboard-footer">
        <span>ESTATEIQ © 2026</span>
        <span>BUILT FOR DUBAI · POWERED BY DATA SCIENCE</span>
        <span>VERSION 1.0.0</span>
      </footer>
    </motion.div>
  )
}

/* MARKET INTELLIGENCE PAGE */

function MarketIntelligencePage() {
  const [distribution, setDistribution] = useState([])
  const [districts, setDistricts] = useState([])
  const [monthlyData, setMonthlyData] = useState([])
  const [loading, setLoading] = useState(true)
  const [error, setError] = useState('')

  const loadMarketIntelligence = useCallback(async () => {
    setLoading(true)
    setError('')

    try {
      const [
        distributionResponse,
        districtsResponse,
        trendsResponse,
      ] = await Promise.all([
        getPropertyDistribution(),
        getTopDistricts(10),
        getMonthlyTrends(),
      ])

      const distributionData = extractArray(distributionResponse)
      const districtData = extractArray(districtsResponse)
      const monthlyTrendData = extractArray(trendsResponse)

      console.log('EstateIQ property distribution:', distributionData)
      console.log('EstateIQ district data:', districtData)
      console.log('EstateIQ monthly trends:', monthlyTrendData)

      setDistribution(distributionData)
      setDistricts(districtData)
      setMonthlyData(monthlyTrendData)
    } catch (err) {
      console.error('Market Intelligence API error:', err)
      setError(
        'Unable to load market intelligence. Check your backend connection and try again.'
      )
    } finally {
      setLoading(false)
    }
  }, [])

  useEffect(() => {
    loadMarketIntelligence()
  }, [loadMarketIntelligence])

  const totalTransactions = distribution.reduce(
    (sum, item) => sum + Number(item.transactions || 0),
    0
  )

  const leadingProperty = distribution[0]
  const leadingDistrict = districts[0]

  const highestTransactionMonth = monthlyData.reduce(
    (highest, current) =>
      Number(current.transaction_value_aed || 0) >
      Number(highest?.transaction_value_aed || 0)
        ? current
        : highest,
    null
  )

  const latestMonth = monthlyData[monthlyData.length - 1]

  const chartTooltipStyle = {
    background: '#111b2e',
    border: '1px solid rgba(53, 213, 245, 0.25)',
    borderRadius: '10px',
    color: '#ffffff',
  }

  return (
    <motion.div
      className="page-content"
      initial={{ opacity: 0, y: 12 }}
      animate={{ opacity: 1, y: 0 }}
      transition={{ duration: 0.3 }}
    >
      <SectionHeading
        eyebrow="DUBAI REAL ESTATE · DATA ANALYTICS"
        title={<>Market <span className="gradient-text">Intelligence.</span></>}
        description="Explore property composition, leading communities and transaction activity through the EstateIQ analytics engine."
      >
        <button
          className="primary-button"
          onClick={loadMarketIntelligence}
          disabled={loading}
          style={{ opacity: loading ? 0.6 : 1 }}
        >
          <RefreshCw size={16} />
          {loading ? 'Refreshing...' : 'Refresh data'}
        </button>
      </SectionHeading>

      {error && (
        <div className="api-error-banner">
          <Activity size={17} />
          {error}
        </div>
      )}

      <div className="dataset-disclaimer" style={{ marginBottom: 22 }}>
        <ShieldCheck size={16} style={{ marginRight: 7, verticalAlign: 'middle' }} />
        <strong>Data scope:</strong> These insights are based on the available
        500-record Dubai property transaction dataset, not the complete Dubai
        real estate market.
      </div>

      <div className="metrics-heading">
        <div>
          <h2>Market indicators</h2>
          <p>Key findings from the available transaction records</p>
        </div>
        <div className="updated-label">
          <Activity size={14} />
          {loading ? 'Updating analytics' : error ? 'Analytics unavailable' : 'Analytics loaded'}
        </div>
      </div>

      <div className="metrics-grid">
        <MetricCard
          index={0}
          metric={{
            label: 'TRANSACTIONS IN DISTRIBUTION',
            value: loading ? '—' : formatNumber(totalTransactions),
            detail: 'Records grouped by property type',
            icon: Database,
            color: 'cyan',
          }}
        />

        <MetricCard
          index={1}
          metric={{
            label: 'LEADING PROPERTY TYPE',
            value: loading
              ? '—'
              : leadingProperty
                ? formatPropertyType(leadingProperty.property_type)
                : 'N/A',
            detail: leadingProperty
              ? `${leadingProperty.share_percent}% of available records`
              : 'Awaiting data',
            icon: Building2,
            color: 'violet',
          }}
        />

        <MetricCard
          index={2}
          metric={{
            label: 'LEADING COMMUNITY',
            value: loading
              ? '—'
              : leadingDistrict?.district || 'N/A',
            detail: leadingDistrict
              ? `${formatNumber(leadingDistrict.transactions)} recorded transactions`
              : 'Awaiting data',
            icon: MapPinned,
            color: 'gold',
          }}
        />

        <MetricCard
          index={3}
          metric={{
            label: 'MONTHS ANALYSED',
            value: loading ? '—' : formatNumber(monthlyData.length),
            detail: latestMonth
              ? `Latest available: ${latestMonth.month}`
              : 'Awaiting data',
            icon: TrendingUp,
            color: 'green',
          }}
        />
      </div>

      <div
        style={{
          display: 'grid',
          gridTemplateColumns: 'repeat(auto-fit, minmax(min(100%, 420px), 1fr))',
          gap: 20,
          marginTop: 22,
        }}
      >
        <div className="panel" style={{ padding: 22, minWidth: 0 }}>
          <div className="panel-header">
            <div>
              <div className="panel-title">
                <PieIcon
                  size={17}
                  style={{ display: 'inline', marginRight: 8, color: '#35d5f5' }}
                />
                Property composition
              </div>
              <div className="panel-subtitle">
                Transaction share by property type
              </div>
            </div>
            <span className="experimental-tag">
              {distribution.length} CATEGORIES
            </span>
          </div>

          {loading ? (
            <div className="chart-empty">
              <Activity size={25} />
              <strong>Loading property distribution...</strong>
            </div>
          ) : distribution.length > 0 ? (
            <>
              <ResponsiveContainer width="100%" height={300}>
                <PieChart>
                  <Pie
                    data={distribution}
                    dataKey="transactions"
                    nameKey="property_type"
                    cx="50%"
                    cy="48%"
                    innerRadius={75}
                    outerRadius={112}
                    paddingAngle={3}
                    stroke="none"
                  >
                    {distribution.map((entry, index) => (
                      <Cell
                        key={entry.property_type || index}
                        fill={CHART_COLORS[index % CHART_COLORS.length]}
                      />
                    ))}
                  </Pie>

                  <Tooltip
                    contentStyle={chartTooltipStyle}
                    formatter={(value, name) => [
                      `${formatNumber(value)} transactions`,
                      formatPropertyType(name),
                    ]}
                  />

                  <Legend
                    verticalAlign="bottom"
                    height={42}
                    formatter={(value) => (
                      <span style={{ color: '#a9b8ca', fontSize: 11 }}>
                        {formatPropertyType(value)}
                      </span>
                    )}
                  />
                </PieChart>
              </ResponsiveContainer>

              <div
                style={{
                  display: 'flex',
                  justifyContent: 'space-between',
                  alignItems: 'center',
                  padding: '13px 15px',
                  background: 'rgba(53, 213, 245, 0.06)',
                  border: '1px solid rgba(53, 213, 245, 0.12)',
                  borderRadius: 10,
                  marginTop: 8,
                }}
              >
                <span style={{ color: '#9aabc0', fontSize: 12 }}>
                  Total transactions
                </span>
                <strong style={{ color: '#35d5f5', fontSize: 18 }}>
                  {formatNumber(totalTransactions)}
                </strong>
              </div>

              <div className="chart-footnote">
                Apartments and villas account for most records in this dataset.
              </div>
            </>
          ) : (
            <div className="chart-empty">
              <strong>No property distribution available</strong>
            </div>
          )}
        </div>

        <div className="panel" style={{ padding: 22, minWidth: 0 }}>
          <div className="panel-header">
            <div>
              <div className="panel-title">
                <BarChart3
                  size={17}
                  style={{ display: 'inline', marginRight: 8, color: '#9275ff' }}
                />
                Leading Dubai communities
              </div>
              <div className="panel-subtitle">
                Top 10 districts by recorded transactions
              </div>
            </div>
            <span className="experimental-tag">TOP 10</span>
          </div>

          {loading ? (
            <div className="chart-empty">
              <Activity size={25} />
              <strong>Loading district data...</strong>
            </div>
          ) : districts.length > 0 ? (
            <>
              <ResponsiveContainer width="100%" height={365}>
                <BarChart
                  data={districts}
                  layout="vertical"
                  margin={{ top: 5, right: 18, left: 5, bottom: 5 }}
                >
                  <CartesianGrid
                    stroke="rgba(150, 180, 210, 0.10)"
                    horizontal={false}
                  />

                  <XAxis
                    type="number"
                    tick={{ fill: '#8291a7', fontSize: 10 }}
                    axisLine={false}
                    tickLine={false}
                    allowDecimals={false}
                  />

                  <YAxis
                    type="category"
                    dataKey="district"
                    width={145}
                    tick={{ fill: '#a9b8ca', fontSize: 10 }}
                    axisLine={false}
                    tickLine={false}
                  />

                  <Tooltip
                    contentStyle={chartTooltipStyle}
                    formatter={(value) => [
                      `${formatNumber(value)} transactions`,
                      'Recorded activity',
                    ]}
                  />

                  <Bar
                    dataKey="transactions"
                    fill="#9275ff"
                    radius={[0, 6, 6, 0]}
                    barSize={17}
                  />
                </BarChart>
              </ResponsiveContainer>

              <div className="chart-footnote">
                Rankings reflect the available dataset only, not total
                community-wide property activity.
              </div>
            </>
          ) : (
            <div className="chart-empty">
              <strong>No district data available</strong>
            </div>
          )}
        </div>
      </div>

      <div className="panel" style={{ padding: 22, marginTop: 20 }}>
        <div className="panel-header">
          <div>
            <div className="panel-title">
              <TrendingUp
                size={17}
                style={{ display: 'inline', marginRight: 8, color: '#35d5f5' }}
              />
              Monthly transaction activity
            </div>
            <div className="panel-subtitle">
              Recorded transaction count across the available timeline
            </div>
          </div>

          <span className="experimental-tag">
            {monthlyData.length} MONTHS
          </span>
        </div>

        {loading ? (
          <div className="chart-empty">
            <Activity size={25} />
            <strong>Loading monthly trends...</strong>
          </div>
        ) : monthlyData.length > 0 ? (
          <>
            <ResponsiveContainer width="100%" height={320}>
              <AreaChart
                data={monthlyData}
                margin={{ top: 15, right: 12, left: -12, bottom: 5 }}
              >
                <defs>
                  <linearGradient
                    id="marketTrendGradient"
                    x1="0"
                    y1="0"
                    x2="0"
                    y2="1"
                  >
                    <stop offset="0%" stopColor="#9275ff" stopOpacity={0.35} />
                    <stop offset="95%" stopColor="#9275ff" stopOpacity={0.01} />
                  </linearGradient>
                </defs>

                <CartesianGrid
                  stroke="rgba(150, 180, 210, 0.10)"
                  vertical={false}
                />

                <XAxis
                  dataKey="month"
                  tick={{ fill: '#8291a7', fontSize: 10 }}
                  axisLine={false}
                  tickLine={false}
                  minTickGap={28}
                />

                <YAxis
                  tick={{ fill: '#8291a7', fontSize: 10 }}
                  axisLine={false}
                  tickLine={false}
                  allowDecimals={false}
                />

                <Tooltip
                  contentStyle={chartTooltipStyle}
                  labelStyle={{ color: '#35d5f5' }}
                  formatter={(value) => [
                    `${formatNumber(value)} transactions`,
                    'Monthly activity',
                  ]}
                />

                <Area
                  type="monotone"
                  dataKey="transactions"
                  stroke="#9275ff"
                  strokeWidth={2.5}
                  fill="url(#marketTrendGradient)"
                  activeDot={{ r: 5, fill: '#35d5f5' }}
                />
              </AreaChart>
            </ResponsiveContainer>

            <div className="chart-footnote">
              Each point represents the recorded transactions in that month.
              The dataset contains a limited number of records per month.
            </div>
          </>
        ) : (
          <div className="chart-empty">
            <strong>No monthly trend data available</strong>
          </div>
        )}
      </div>

      <div className="metrics-heading" style={{ marginTop: 28 }}>
        <div>
          <h2>Analytical observations</h2>
          <p>Insights calculated from the loaded dataset</p>
        </div>
      </div>

      <div
        style={{
          display: 'grid',
          gridTemplateColumns: 'repeat(auto-fit, minmax(min(100%, 250px), 1fr))',
          gap: 16,
        }}
      >
        <div className="panel" style={{ padding: 20 }}>
          <div className="integrity-icon cyan-soft">
            <Building2 size={19} />
          </div>
          <div className="panel-title" style={{ marginTop: 14 }}>
            Property composition
          </div>
          <p className="panel-subtitle" style={{ lineHeight: 1.7 }}>
            {leadingProperty
              ? `${formatPropertyType(leadingProperty.property_type)} represents ${leadingProperty.share_percent}% of the recorded property transactions.`
              : 'Property composition data is not available.'}
          </p>
        </div>

        <div className="panel" style={{ padding: 20 }}>
          <div className="integrity-icon violet-soft">
            <MapPinned size={19} />
          </div>
          <div className="panel-title" style={{ marginTop: 14 }}>
            Community activity
          </div>
          <p className="panel-subtitle" style={{ lineHeight: 1.7 }}>
            {leadingDistrict
              ? `${leadingDistrict.district} leads the available district records with ${leadingDistrict.transactions} transactions.`
              : 'District data is not available.'}
          </p>
        </div>

        <div className="panel" style={{ padding: 20 }}>
          <div className="integrity-icon gold-soft">
            <Activity size={19} />
          </div>
          <div className="panel-title" style={{ marginTop: 14 }}>
            Highest monthly value
          </div>
          <p className="panel-subtitle" style={{ lineHeight: 1.7 }}>
            {highestTransactionMonth
              ? `${highestTransactionMonth.month} has the highest recorded monthly transaction value at ${formatCompactAED(highestTransactionMonth.transaction_value_aed)}.`
              : 'Monthly transaction value data is not available.'}
          </p>
        </div>
      </div>

      <div className="dataset-disclaimer" style={{ marginTop: 24 }}>
        <strong>Important interpretation note:</strong> EstateIQ currently
        analyses a 500-record dataset. Monthly transaction values and district
        rankings are descriptive statistics from this sample. They should not
        be interpreted as comprehensive Dubai market totals, forecasts or
        investment recommendations.
      </div>

      <footer className="dashboard-footer">
        <span>ESTATEIQ © 2026</span>
        <span>DUBAI MARKET INTELLIGENCE</span>
        <span>VERSION 1.0.0</span>
      </footer>
    </motion.div>
  )
}

function PlaceholderPage({ activePage }) {
  const pageDetails = {
    'Property Explorer': {
      icon: Building2,
      title: 'Property Explorer',
      description: 'Explore property records and transaction details from the EstateIQ database.',
    },
    'Dubai Map': {
      icon: MapPinned,
      title: 'Dubai Geographic Intelligence',
      description: 'Explore the geographic distribution of real estate transactions across Dubai.',
    },
    'Price Prediction': {
      icon: BrainCircuit,
      title: 'AI Price Prediction',
      description: 'Estimate property values using the EstateIQ experimental machine learning pipeline.',
    },
    'Prediction History': {
      icon: History,
      title: 'Prediction History',
      description: 'Review previous property valuation requests and their prediction results.',
    },
    Settings: {
      icon: Settings,
      title: 'Workspace Settings',
      description: 'Manage your EstateIQ workspace and application preferences.',
    },
  }

  const details = pageDetails[activePage] || pageDetails['Property Explorer']
  const Icon = details.icon

  return (
    <motion.div
      className="page-content placeholder-page"
      initial={{ opacity: 0, y: 12 }}
      animate={{ opacity: 1, y: 0 }}
      transition={{ duration: 0.3 }}
    >
      <SectionHeading
        eyebrow="ESTATEIQ WORKSPACE"
        title={details.title}
        description={details.description}
      />

      <div className="panel placeholder-panel">
        <div className="placeholder-icon">
          <Icon size={34} />
        </div>

        <div className="eyebrow">MODULE INITIALIZED</div>
        <h2>{details.title}</h2>

        <p>
          This module's interface and live backend integration
          will be developed in the next implementation steps.
        </p>

        <div className="module-status">
          <span className="status-dot" />
          UI MODULE READY · API INTEGRATION PENDING
        </div>
      </div>
    </motion.div>
  )
}

function App() {
  const [activePage, setActivePage] = useState('Overview')
  const [mobileOpen, setMobileOpen] = useState(false)
  const [apiOnline, setApiOnline] = useState(false)

  return (
    <div className="app-shell">
      <Sidebar
        activePage={activePage}
        setActivePage={setActivePage}
        mobileOpen={mobileOpen}
        setMobileOpen={setMobileOpen}
        apiOnline={apiOnline}
      />

      <main className="main-area">
        <Topbar
          activePage={activePage}
          setMobileOpen={setMobileOpen}
        />

        <AnimatePresence mode="wait">
          {activePage === 'Overview' ? (
            <Overview
              key="overview"
              setActivePage={setActivePage}
              setApiOnline={setApiOnline}
            />
          ) : activePage === 'Market Intelligence' ? (
            <MarketIntelligencePage key="market-intelligence" />
          ) : activePage === 'Property Explorer' ? (
            <PropertyExplorerPage key="property-explorer" />
          ) : activePage === 'Dubai Map' ? (
            <DubaiMapPage key="dubai-map" />
          ) : (
            <PlaceholderPage
              key={activePage}
              activePage={activePage}
            />
          )}
        </AnimatePresence>
      </main>
    </div>
  )
}

export default App


