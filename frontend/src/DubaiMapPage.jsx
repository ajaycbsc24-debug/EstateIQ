
import { useCallback, useEffect, useRef, useState } from 'react'
import { motion } from 'framer-motion'
import {
  AlertCircle,
  Building2,
  Flame,
  Layers,
  RefreshCw,
  RotateCcw,
  Box,
  Map as MapIcon,
} from 'lucide-react'

import * as maplibregl from 'maplibre-gl'
import { setWorkerUrl } from 'maplibre-gl'
import workerUrl from 'maplibre-gl/dist/maplibre-gl-worker.mjs?worker&url'

import 'maplibre-gl/dist/maplibre-gl.css'
import './DubaiMap.css'
import { getTransactions } from './services/api'

// Configure the MapLibre worker for Vite.
setWorkerUrl(workerUrl)

const DARK_STYLE = 'https://tiles.openfreemap.org/styles/dark'

const DUBAI_CENTER = [55.2708, 25.2048]

const numberFormat = (value) =>
  new Intl.NumberFormat('en-US', {
    maximumFractionDigits: 0,
  }).format(Number(value) || 0)

const formatAED = (value) => {
  const amount = Number(value) || 0

  if (amount >= 1000000) {
    return `AED ${(amount / 1000000).toFixed(2)}M`
  }

  if (amount >= 1000) {
    return `AED ${(amount / 1000).toFixed(1)}K`
  }

  return `AED ${numberFormat(amount)}`
}

function getTransactionAmount(transaction) {
  const rawAmount =
    transaction.amount_aed ??
    transaction.transaction_amount ??
    transaction.price ??
    0

  const amount = Number(
    typeof rawAmount === 'string'
      ? rawAmount.replace(/,/g, '')
      : rawAmount
  )

  return Number.isFinite(amount) && amount > 0 ? amount : 0
}

function getCoordinates(transaction) {
  const longitude = Number(
    transaction.longitude ?? transaction.long ?? transaction.lon
  )

  const latitude = Number(
    transaction.latitude ?? transaction.lat
  )

  if (
    !Number.isFinite(longitude) ||
    !Number.isFinite(latitude) ||
    longitude < 54 ||
    longitude > 57 ||
    latitude < 23 ||
    latitude > 26
  ) {
    return null
  }

  return [longitude, latitude]
}

function DubaiMapPage() {
  const mapContainerRef = useRef(null)
  const mapRef = useRef(null)
  const popupRef = useRef(null)

  const [transactions, setTransactions] = useState([])
  const [loading, setLoading] = useState(true)
  const [error, setError] = useState('')
  const [mapReady, setMapReady] = useState(false)

  const [mapMode, setMapMode] = useState('3D')
  const [layerMode, setLayerMode] = useState('both')

  const [stats, setStats] = useState({
    total: 0,
    totalValue: 0,
    average: 0,
  })

  const createGeoJSON = useCallback((records) => {
    return {
      type: 'FeatureCollection',
      features: records.flatMap((transaction, index) => {
        const coordinates = getCoordinates(transaction)

        if (!coordinates) {
          return []
        }

        return [{
          type: 'Feature',
          id: index,
          geometry: {
            type: 'Point',
            coordinates,
          },
          properties: {
            id: transaction.id ?? index,
            amount: getTransactionAmount(transaction),
            propertyType:
              transaction.property_type ??
              transaction.property_sub_type ??
              'Property',
            district:
              transaction.area_name ??
              transaction.district ??
              transaction.area ??
              'Dubai',
            date:
              transaction.transaction_date ??
              transaction.date ??
              'Not available',
          },
        }]
      }),
    }
  }, [])

  const loadTransactions = useCallback(async () => {
    setLoading(true)
    setError('')

    try {
      const response = await getTransactions(500, 0)

      const records = response.data?.transactions || []

      const validRecords = records.filter((transaction) => {
        return getCoordinates(transaction) !== null
      })

      setTransactions(validRecords)

      const totalValue = validRecords.reduce((sum, transaction) => {
        return sum + getTransactionAmount(transaction)
      }, 0)

      setStats({
        total: validRecords.length,
        totalValue,
        average:
          validRecords.length > 0
            ? totalValue / validRecords.length
            : 0,
      })

      if (validRecords.length === 0) {
        setError(
          'No transactions with valid Dubai coordinates were found.'
        )
      }
    } catch (err) {
      console.error('Transaction loading error:', err)

      setError(
        'Unable to load transaction data. Check that your backend is running.'
      )
    } finally {
      setLoading(false)
    }
  }, [])

  // Load transaction data.
  useEffect(() => {
    loadTransactions()
  }, [loadTransactions])

  // Initialize MapLibre.
  useEffect(() => {
    if (
      !mapContainerRef.current ||
      mapRef.current ||
      transactions.length === 0
    ) {
      return
    }

    const geoJSON = createGeoJSON(transactions)

    const map = new maplibregl.Map({
      container: mapContainerRef.current,
      style: DARK_STYLE,
      center: DUBAI_CENTER,
      zoom: 10.8,
      pitch: 58,
      bearing: -22,
      maxPitch: 75,
      antialias: true,
    })

    mapRef.current = map

    // Map controls.
    map.addControl(
      new maplibregl.NavigationControl({
        visualizePitch: true,
      }),
      'top-right'
    )

    map.addControl(
      new maplibregl.ScaleControl({
        maxWidth: 100,
        unit: 'metric',
      }),
      'bottom-left'
    )

    // Report external style and tile errors.
    map.on('error', (event) => {
      if (event.error) {
        console.error('MapLibre error:', event.error)
      }
    })

    map.on('load', () => {
      // Transaction data source.
      map.addSource('estateiq-transactions', {
        type: 'geojson',
        data: geoJSON,
        cluster: true,
        clusterRadius: 55,
        clusterMaxZoom: 14,
      })

      // Safe amount expression.
      const safeAmountExpression = [
        'coalesce',
        ['to-number', ['get', 'amount']],
        0,
      ]

      // Transaction heatmap.
      map.addLayer({
        id: 'estateiq-heatmap-layer',
        type: 'heatmap',
        source: 'estateiq-transactions',
        maxzoom: 15,
        paint: {
          'heatmap-weight': [
            'interpolate',
            ['linear'],
            safeAmountExpression,
            0,
            0.2,
            10000000,
            1,
          ],

          'heatmap-intensity': [
            'interpolate',
            ['linear'],
            ['zoom'],
            8,
            1,
            15,
            3,
          ],

          'heatmap-radius': [
            'interpolate',
            ['linear'],
            ['zoom'],
            8,
            15,
            15,
            35,
          ],

          'heatmap-opacity': 0.8,

          'heatmap-color': [
            'interpolate',
            ['linear'],
            ['heatmap-density'],
            0,
            'rgba(0, 0, 0, 0)',
            0.2,
            '#312e81',
            0.4,
            '#2563eb',
            0.6,
            '#06b6d4',
            0.8,
            '#f59e0b',
            1,
            '#ef4444',
          ],
        },
      })

      // Transaction clusters.
      map.addLayer({
        id: 'estateiq-clusters',
        type: 'circle',
        source: 'estateiq-transactions',
        filter: ['has', 'point_count'],
        paint: {
          'circle-color': [
            'step',
            ['get', 'point_count'],
            '#06b6d4',
            20,
            '#6366f1',
            60,
            '#a855f7',
          ],
          'circle-radius': [
            'step',
            ['get', 'point_count'],
            18,
            20,
            25,
            60,
            32,
          ],
          'circle-stroke-width': 2,
          'circle-stroke-color': '#ffffff',
          'circle-opacity': 0.9,
        },
      })

      // Cluster labels.
      // Use the style's default font stack instead of a hardcoded font.
      map.addLayer({
        id: 'estateiq-cluster-count',
        type: 'symbol',
        source: 'estateiq-transactions',
        filter: ['has', 'point_count'],
        layout: {
          'text-field': ['get', 'point_count_abbreviated'],
          'text-size': 12,
        },
        paint: {
          'text-color': '#ffffff',
        },
      })

      // Individual transaction markers.
      map.addLayer({
        id: 'estateiq-points',
        type: 'circle',
        source: 'estateiq-transactions',
        filter: ['!', ['has', 'point_count']],
        paint: {
          'circle-radius': [
            'interpolate',
            ['linear'],
            ['zoom'],
            8,
            4,
            15,
            8,
          ],

          'circle-color': [
            'interpolate',
            ['linear'],
            safeAmountExpression,
            0,
            '#06b6d4',
            1000000,
            '#22d3ee',
            5000000,
            '#a78bfa',
            20000000,
            '#f59e0b',
          ],

          'circle-stroke-width': 1.5,
          'circle-stroke-color': '#ffffff',
          'circle-opacity': 0.95,
        },
      })

      // OpenStreetMap building vector tiles.
      map.addSource('estateiq-buildings', {
        type: 'vector',
        url: 'https://tiles.openfreemap.org/planet',
      })

      // 3D building extrusions.
      map.addLayer({
        id: 'estateiq-3d-buildings',
        source: 'estateiq-buildings',
        'source-layer': 'building',
        type: 'fill-extrusion',
        minzoom: 13,
        paint: {
          'fill-extrusion-color': [
            'interpolate',
            ['linear'],
            ['coalesce', ['get', 'render_height'], 0],
            0,
            '#263b5b',
            50,
            '#315b83',
            150,
            '#427da0',
          ],

          'fill-extrusion-height': [
            'coalesce',
            ['get', 'render_height'],
            ['get', 'height'],
            0,
          ],

          'fill-extrusion-base': [
            'coalesce',
            ['get', 'render_min_height'],
            ['get', 'min_height'],
            0,
          ],

          'fill-extrusion-opacity': 0.82,
        },
      })

      map.setLayoutProperty(
        'estateiq-3d-buildings',
        'visibility',
        'visible'
      )

      setMapReady(true)
    })

    // Expand transaction clusters when clicked.
    map.on('click', 'estateiq-clusters', (event) => {
      const features = map.queryRenderedFeatures(event.point, {
        layers: ['estateiq-clusters'],
      })

      const clusterFeature = features[0]
      const clusterId = clusterFeature?.properties?.cluster_id

      if (clusterId === undefined) return

      const source = map.getSource('estateiq-transactions')

      source.getClusterExpansionZoom(clusterId, (err, zoom) => {
        if (err || !clusterFeature) return

        map.easeTo({
          center: clusterFeature.geometry.coordinates,
          zoom,
        })
      })
    })

    // Display transaction information on marker click.
    map.on('click', 'estateiq-points', (event) => {
      const feature = event.features?.[0]

      if (!feature) return

      const properties = feature.properties
      const coordinates = feature.geometry.coordinates.slice()

      popupRef.current?.remove()

      const popupContent = document.createElement('div')
      popupContent.style.padding = '8px'
      popupContent.style.color = '#111827'
      popupContent.style.minWidth = '180px'

      const title = document.createElement('strong')
      title.textContent = properties.propertyType

      const district = document.createElement('p')
      district.textContent = `District: ${properties.district}`

      const amount = document.createElement('p')
      amount.textContent = `Price: ${formatAED(properties.amount)}`

      const date = document.createElement('p')
      date.textContent = `Date: ${properties.date}`

      popupContent.append(title, district, amount, date)

      popupRef.current = new maplibregl.Popup({
        offset: 12,
        closeButton: true,
      })
        .setLngLat(coordinates)
        .setDOMContent(popupContent)
        .addTo(map)
    })

    // Cursor interactions.
    map.on('mouseenter', 'estateiq-points', () => {
      map.getCanvas().style.cursor = 'pointer'
    })

    map.on('mouseleave', 'estateiq-points', () => {
      map.getCanvas().style.cursor = ''
    })

    map.on('mouseenter', 'estateiq-clusters', () => {
      map.getCanvas().style.cursor = 'pointer'
    })

    map.on('mouseleave', 'estateiq-clusters', () => {
      map.getCanvas().style.cursor = ''
    })

    // Cleanup.
    return () => {
      popupRef.current?.remove()
      popupRef.current = null

      map.remove()
      mapRef.current = null

      setMapReady(false)
    }
  }, [transactions, createGeoJSON])

  // Control heatmap and marker visibility.
  useEffect(() => {
    const map = mapRef.current

    if (!map || !mapReady) return

    const heatmapVisibility =
      layerMode === 'both' || layerMode === 'heatmap'
        ? 'visible'
        : 'none'

    const markerVisibility =
      layerMode === 'both' || layerMode === 'markers'
        ? 'visible'
        : 'none'

    if (map.getLayer('estateiq-heatmap-layer')) {
      map.setLayoutProperty(
        'estateiq-heatmap-layer',
        'visibility',
        heatmapVisibility
      )
    }

    ;[
      'estateiq-clusters',
      'estateiq-cluster-count',
      'estateiq-points',
    ].forEach((layerId) => {
      if (map.getLayer(layerId)) {
        map.setLayoutProperty(
          layerId,
          'visibility',
          markerVisibility
        )
      }
    })
  }, [layerMode, mapReady])

  // Reset map camera.
  const resetCamera = () => {
    mapRef.current?.flyTo({
      center: DUBAI_CENTER,
      zoom: 10.8,
      pitch: mapMode === '3D' ? 58 : 0,
      bearing: mapMode === '3D' ? -22 : 0,
      duration: 1500,
    })
  }

  // Switch between 2D and 3D.
  const toggleMapMode = () => {
    const nextMode = mapMode === '3D' ? '2D' : '3D'

    setMapMode(nextMode)

    mapRef.current?.easeTo({
      pitch: nextMode === '3D' ? 58 : 0,
      bearing: nextMode === '3D' ? -22 : 0,
      duration: 1200,
    })
  }

  return (
    <div className="estateiq-map-page">
      <div className="estateiq-map-header">
        <div>
          <motion.div
            initial={{ opacity: 0, y: 10 }}
            animate={{ opacity: 1, y: 0 }}
          >
            <span className="estateiq-map-eyebrow">
              REAL ESTATE INTELLIGENCE
            </span>

            <h1>Dubai Market Map</h1>

            <p>
              Explore historical property transactions across Dubai
              with interactive geospatial analytics.
            </p>
          </motion.div>
        </div>

        <div className="estateiq-map-actions">
          <button
            className="estateiq-map-action"
            onClick={toggleMapMode}
            type="button"
          >
            {mapMode === '3D' ? (
              <MapIcon size={16} />
            ) : (
              <Box size={16} />
            )}
            {mapMode === '3D' ? '2D View' : '3D View'}
          </button>

          <button
            className="estateiq-map-action"
            onClick={resetCamera}
            type="button"
          >
            <RotateCcw size={16} />
            Reset View
          </button>

          <button
            className="estateiq-map-action"
            onClick={loadTransactions}
            type="button"
            disabled={loading}
          >
            <RefreshCw
              size={16}
              className={loading ? 'estateiq-spinning' : ''}
            />
            Refresh
          </button>
        </div>
      </div>

      <div className="estateiq-map-stats">
        <div className="estateiq-map-stat">
          <Building2 size={20} />
          <div>
            <span>Total Transactions</span>
            <strong>{numberFormat(stats.total)}</strong>
          </div>
        </div>

        <div className="estateiq-map-stat">
          <Layers size={20} />
          <div>
            <span>Total Transaction Value</span>
            <strong>{formatAED(stats.totalValue)}</strong>
          </div>
        </div>

        <div className="estateiq-map-stat">
          <Flame size={20} />
          <div>
            <span>Average Transaction</span>
            <strong>{formatAED(stats.average)}</strong>
          </div>
        </div>
      </div>

      <div className="estateiq-map-toolbar">
        <div className="estateiq-map-toolbar-title">
          <MapIcon size={17} />
          <span>Interactive Dubai Map</span>
          {mapReady && <span className="estateiq-map-live-dot" />}
        </div>

        <div className="estateiq-map-layer-control">
          <button
            type="button"
            className={layerMode === 'both' ? 'active' : ''}
            onClick={() => setLayerMode('both')}
          >
            Both
          </button>

          <button
            type="button"
            className={layerMode === 'heatmap' ? 'active' : ''}
            onClick={() => setLayerMode('heatmap')}
          >
            Heatmap
          </button>

          <button
            type="button"
            className={layerMode === 'markers' ? 'active' : ''}
            onClick={() => setLayerMode('markers')}
          >
            Markers
          </button>
        </div>
      </div>

      <div className="estateiq-maplibre-canvas">
        {loading && (
          <div className="estateiq-map-loading">
            <RefreshCw size={24} className="estateiq-spinning" />
            <span>Loading Dubai transaction data...</span>
          </div>
        )}

        {error && !loading && (
          <div className="estateiq-map-error">
            <AlertCircle size={20} />
            <span>{error}</span>
          </div>
        )}

        <div
          ref={mapContainerRef}
          className="estateiq-maplibre-container"
        />
      </div>

      <div className="estateiq-map-legend">
        <div>
          <span className="estateiq-legend-dot cyan" />
          Individual transactions
        </div>

        <div>
          <span className="estateiq-legend-dot violet" />
          Transaction clusters
        </div>

        <div>
          <span className="estateiq-legend-dot orange" />
          High-value areas
        </div>
      </div>

      <div className="estateiq-map-disclaimer">
        <AlertCircle size={15} />
        <span>
          This map displays historical transaction records from the
          project's dataset. It does not represent live property
          listings or real-time market prices. Building data is
          provided by OpenStreetMap through OpenFreeMap.
        </span>
      </div>
    </div>
  )
}

export default DubaiMapPage
