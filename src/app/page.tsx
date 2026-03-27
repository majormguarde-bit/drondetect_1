'use client'

import { useState, useEffect, useCallback } from 'react'
import { Card, CardContent, CardDescription, CardHeader, CardTitle } from '@/components/ui/card'
import { Badge } from '@/components/ui/badge'
import { Button } from '@/components/ui/button'
import { Progress } from '@/components/ui/progress'
import { Separator } from '@/components/ui/separator'
import { Switch } from '@/components/ui/switch'
import { Label } from '@/components/ui/label'
import { 
  Activity, 
  Radio, 
  AlertTriangle, 
  Plane, 
  Wifi, 
  WifiOff,
  Play,
  Square,
  Download,
  RefreshCw,
  Settings,
  Radar,
  Signal,
  Clock,
  Zap
} from 'lucide-react'

// Types
interface Detection {
  timestamp: string
  frequency_band: string
  frequency_mhz: number
  signal_strength_db: number
  confidence: number
  drone_type: string
  duration_ms: number
}

interface FrequencyBand {
  key: string
  name: string
  center_freq_mhz: number
  bandwidth_mhz: number
  description: string
  drone_types: string[]
  monitored: boolean
}

interface SystemStatus {
  running: boolean
  timestamp: string
  simulation_mode: boolean
  statistics: {
    total_detections: number
    total_scans: number
    detections_by_band: Record<string, number>
    last_scan_time: string
  }
}

// Demo data for preview
const DEMO_DETECTIONS: Detection[] = [
  {
    timestamp: new Date().toISOString(),
    frequency_band: '2.4 GHz Data',
    frequency_mhz: 2437.5,
    signal_strength_db: -35.2,
    confidence: 0.87,
    drone_type: 'DJI Mavic 3',
    duration_ms: 125
  },
  {
    timestamp: new Date(Date.now() - 30000).toISOString(),
    frequency_band: '433 MHz Control',
    frequency_mhz: 433.92,
    signal_strength_db: -42.8,
    confidence: 0.72,
    drone_type: 'Hubsan X4',
    duration_ms: 85
  },
  {
    timestamp: new Date(Date.now() - 120000).toISOString(),
    frequency_band: '5.8 GHz Video',
    frequency_mhz: 5805.0,
    signal_strength_db: -28.5,
    confidence: 0.94,
    drone_type: 'FPV Racing',
    duration_ms: 450
  }
]

const DEMO_FREQUENCIES: FrequencyBand[] = [
  { key: '433_control', name: '433 MHz Control', center_freq_mhz: 433.92, bandwidth_mhz: 2, description: 'ISM band control links', drone_types: ['Hubsan', 'Syma', 'Generic RC'], monitored: true },
  { key: '868_control', name: '868 MHz Control', center_freq_mhz: 868.0, bandwidth_mhz: 2, description: 'EU control links', drone_types: ['DJI (EU)', 'Parrot'], monitored: true },
  { key: '915_control', name: '915 MHz Control', center_freq_mhz: 915.0, bandwidth_mhz: 2, description: 'US control links', drone_types: ['DJI (US)', 'Autel'], monitored: false },
  { key: '24_data', name: '2.4 GHz Data', center_freq_mhz: 2440.0, bandwidth_mhz: 20, description: 'WiFi-подобные сигналы', drone_types: ['DJI Mavic', 'Phantom', 'Mini'], monitored: true },
  { key: '58_video', name: '5.8 GHz Video', center_freq_mhz: 5800.0, bandwidth_mhz: 10, description: 'FPV video transmitters', drone_types: ['FPV Racing', 'DJI FPV'], monitored: true },
]

export default function DroneDetectorDashboard() {
  const [isRunning, setIsRunning] = useState(true)
  const [detections, setDetections] = useState<Detection[]>(DEMO_DETECTIONS)
  const [frequencies, setFrequencies] = useState<FrequencyBand[]>(DEMO_FREQUENCIES)
  const [stats, setStats] = useState({
    totalDetections: 127,
    totalScans: 15420,
    uptime: '2h 34m'
  })
  const [isLoading, setIsLoading] = useState(false)
  const [lastUpdate, setLastUpdate] = useState(new Date())

  // Simulate real-time updates
  useEffect(() => {
    if (!isRunning) return

    const interval = setInterval(() => {
      // Simulate new detection with 15% probability
      if (Math.random() < 0.15) {
        const newDetection: Detection = {
          timestamp: new Date().toISOString(),
          frequency_band: DEMO_FREQUENCIES[Math.floor(Math.random() * DEMO_FREQUENCIES.length)].name,
          frequency_mhz: 433.92 + Math.random() * 2,
          signal_strength_db: -20 - Math.random() * 40,
          confidence: 0.5 + Math.random() * 0.5,
          drone_type: ['DJI Mavic', 'FPV Racing', 'Hubsan X4', 'Syma X5', 'Parrot Anafi'][Math.floor(Math.random() * 5)],
          duration_ms: Math.random() * 500
        }
        setDetections(prev => [newDetection, ...prev.slice(0, 19)])
        setStats(prev => ({
          ...prev,
          totalDetections: prev.totalDetections + 1,
          totalScans: prev.totalScans + 1
        }))
      }
      setLastUpdate(new Date())
    }, 2000)

    return () => clearInterval(interval)
  }, [isRunning])

  const handleStart = useCallback(() => {
    setIsLoading(true)
    setTimeout(() => {
      setIsRunning(true)
      setIsLoading(false)
    }, 500)
  }, [])

  const handleStop = useCallback(() => {
    setIsLoading(true)
    setTimeout(() => {
      setIsRunning(false)
      setIsLoading(false)
    }, 500)
  }, [])

  const handleRefresh = useCallback(() => {
    setIsLoading(true)
    setTimeout(() => setIsLoading(false), 300)
  }, [])

  const handleExport = useCallback(() => {
    const data = {
      export_time: new Date().toISOString(),
      detections,
      statistics: stats
    }
    const blob = new Blob([JSON.stringify(data, null, 2)], { type: 'application/json' })
    const url = URL.createObjectURL(blob)
    const a = document.createElement('a')
    a.href = url
    a.download = `drone-detections-${new Date().toISOString().split('T')[0]}.json`
    a.click()
    URL.revokeObjectURL(url)
  }, [detections, stats])

  const toggleFrequency = useCallback((key: string) => {
    setFrequencies(prev => 
      prev.map(f => f.key === key ? { ...f, monitored: !f.monitored } : f)
    )
  }, [])

  const formatTime = (isoString: string) => {
    const date = new Date(isoString)
    return date.toLocaleTimeString('ru-RU', { hour: '2-digit', minute: '2-digit', second: '2-digit' })
  }

  const getConfidenceColor = (confidence: number) => {
    if (confidence >= 0.8) return 'bg-green-500'
    if (confidence >= 0.6) return 'bg-yellow-500'
    return 'bg-red-500'
  }

  return (
    <div className="min-h-screen bg-gradient-to-br from-slate-900 via-slate-800 to-slate-900">
      {/* Header */}
      <header className="border-b border-slate-700/50 bg-slate-900/50 backdrop-blur-sm sticky top-0 z-50">
        <div className="container mx-auto px-4 py-4">
          <div className="flex items-center justify-between">
            <div className="flex items-center gap-3">
              <div className="p-2 bg-blue-500/20 rounded-lg">
                <Radar className="w-6 h-6 text-blue-400" />
              </div>
              <div>
                <h1 className="text-xl font-bold text-white">Drone Detector</h1>
                <p className="text-xs text-slate-400">Raspberry Pi + RTL-SDR Monitor</p>
              </div>
            </div>
            
            <div className="flex items-center gap-4">
              <Badge 
                variant={isRunning ? "default" : "secondary"}
                className={`px-3 py-1 ${isRunning ? 'bg-green-500/20 text-green-400 border-green-500/50' : 'bg-slate-700 text-slate-400'}`}
              >
                {isRunning ? (
                  <><Activity className="w-3 h-3 mr-1 animate-pulse" /> RUNNING</>
                ) : (
                  <><Square className="w-3 h-3 mr-1" /> STOPPED</>
                )}
              </Badge>
              
              <div className="text-xs text-slate-500">
                Last update: {lastUpdate.toLocaleTimeString('ru-RU')}
              </div>
            </div>
          </div>
        </div>
      </header>

      <main className="container mx-auto px-4 py-6">
        {/* Alert Banner */}
        {detections.length > 0 && detections[0].confidence > 0.8 && (
          <div className="mb-6 p-4 bg-red-500/10 border border-red-500/30 rounded-lg animate-pulse">
            <div className="flex items-center gap-3">
              <AlertTriangle className="w-5 h-5 text-red-400" />
              <div>
                <span className="font-medium text-red-400">High Confidence Detection: </span>
                <span className="text-white">{detections[0].drone_type}</span>
                <span className="text-slate-400"> at {detections[0].frequency_mhz.toFixed(2)} MHz</span>
              </div>
            </div>
          </div>
        )}

        {/* Stats Cards */}
        <div className="grid grid-cols-2 md:grid-cols-4 gap-4 mb-6">
          <Card className="bg-slate-800/50 border-slate-700/50">
            <CardContent className="p-4">
              <div className="flex items-center justify-between">
                <div>
                  <p className="text-xs text-slate-400 mb-1">Total Detections</p>
                  <p className="text-2xl font-bold text-white">{stats.totalDetections}</p>
                </div>
                <Plane className="w-8 h-8 text-blue-400/50" />
              </div>
            </CardContent>
          </Card>
          
          <Card className="bg-slate-800/50 border-slate-700/50">
            <CardContent className="p-4">
              <div className="flex items-center justify-between">
                <div>
                  <p className="text-xs text-slate-400 mb-1">Scan Cycles</p>
                  <p className="text-2xl font-bold text-white">{stats.totalScans.toLocaleString()}</p>
                </div>
                <Activity className="w-8 h-8 text-green-400/50" />
              </div>
            </CardContent>
          </Card>
          
          <Card className="bg-slate-800/50 border-slate-700/50">
            <CardContent className="p-4">
              <div className="flex items-center justify-between">
                <div>
                  <p className="text-xs text-slate-400 mb-1">Uptime</p>
                  <p className="text-2xl font-bold text-white">{stats.uptime}</p>
                </div>
                <Clock className="w-8 h-8 text-purple-400/50" />
              </div>
            </CardContent>
          </Card>
          
          <Card className="bg-slate-800/50 border-slate-700/50">
            <CardContent className="p-4">
              <div className="flex items-center justify-between">
                <div>
                  <p className="text-xs text-slate-400 mb-1">Active Bands</p>
                  <p className="text-2xl font-bold text-white">{frequencies.filter(f => f.monitored).length}</p>
                </div>
                <Signal className="w-8 h-8 text-yellow-400/50" />
              </div>
            </CardContent>
          </Card>
        </div>

        <div className="grid grid-cols-1 lg:grid-cols-3 gap-6">
          {/* Detections List */}
          <div className="lg:col-span-2">
            <Card className="bg-slate-800/50 border-slate-700/50">
              <CardHeader className="pb-3">
                <div className="flex items-center justify-between">
                  <CardTitle className="text-white flex items-center gap-2">
                    <Radio className="w-5 h-5 text-blue-400" />
                    Recent Detections
                  </CardTitle>
                  <Badge variant="outline" className="border-slate-600 text-slate-400">
                    {detections.length} events
                  </Badge>
                </div>
                <CardDescription className="text-slate-500">
                  Real-time drone signal detections
                </CardDescription>
              </CardHeader>
              <CardContent>
                <div className="space-y-3 max-h-96 overflow-y-auto pr-2 custom-scrollbar">
                  {detections.map((d, i) => (
                    <div 
                      key={i} 
                      className="p-3 bg-slate-700/30 rounded-lg border border-slate-600/30 hover:bg-slate-700/50 transition-colors"
                    >
                      <div className="flex items-start justify-between">
                        <div className="flex-1">
                          <div className="flex items-center gap-2 mb-1">
                            <Plane className="w-4 h-4 text-blue-400" />
                            <span className="font-medium text-white">{d.drone_type}</span>
                            <Badge 
                              variant="outline" 
                              className={`text-xs ${getConfidenceColor(d.confidence)} border-0 text-white`}
                            >
                              {(d.confidence * 100).toFixed(0)}%
                            </Badge>
                          </div>
                          <div className="flex items-center gap-4 text-xs text-slate-400">
                            <span className="flex items-center gap-1">
                              <Signal className="w-3 h-3" />
                              {d.frequency_mhz.toFixed(2)} MHz
                            </span>
                            <span className="flex items-center gap-1">
                              <Zap className="w-3 h-3" />
                              {d.signal_strength_db.toFixed(1)} dB
                            </span>
                            <span>{d.frequency_band}</span>
                          </div>
                        </div>
                        <div className="text-xs text-slate-500 text-right">
                          {formatTime(d.timestamp)}
                        </div>
                      </div>
                    </div>
                  ))}
                  
                  {detections.length === 0 && (
                    <div className="text-center py-8 text-slate-500">
                      <Radio className="w-8 h-8 mx-auto mb-2 opacity-50" />
                      <p>No detections yet. Waiting for drone signals...</p>
                    </div>
                  )}
                </div>
              </CardContent>
            </Card>
          </div>

          {/* Sidebar */}
          <div className="space-y-6">
            {/* Controls */}
            <Card className="bg-slate-800/50 border-slate-700/50">
              <CardHeader className="pb-3">
                <CardTitle className="text-white text-sm flex items-center gap-2">
                  <Settings className="w-4 h-4" />
                  Controls
                </CardTitle>
              </CardHeader>
              <CardContent className="space-y-4">
                <div className="grid grid-cols-2 gap-2">
                  <Button 
                    onClick={handleStart}
                    disabled={isRunning || isLoading}
                    className="bg-green-600 hover:bg-green-700"
                  >
                    <Play className="w-4 h-4 mr-1" /> Start
                  </Button>
                  <Button 
                    onClick={handleStop}
                    disabled={!isRunning || isLoading}
                    variant="destructive"
                  >
                    <Square className="w-4 h-4 mr-1" /> Stop
                  </Button>
                </div>
                <div className="grid grid-cols-2 gap-2">
                  <Button onClick={handleRefresh} variant="outline" className="border-slate-600 text-slate-300">
                    <RefreshCw className={`w-4 h-4 mr-1 ${isLoading ? 'animate-spin' : ''}`} /> Refresh
                  </Button>
                  <Button onClick={handleExport} variant="outline" className="border-slate-600 text-slate-300">
                    <Download className="w-4 h-4 mr-1" /> Export
                  </Button>
                </div>
              </CardContent>
            </Card>

            {/* Frequency Bands */}
            <Card className="bg-slate-800/50 border-slate-700/50">
              <CardHeader className="pb-3">
                <CardTitle className="text-white text-sm flex items-center gap-2">
                  <Wifi className="w-4 h-4" />
                  Frequency Bands
                </CardTitle>
              </CardHeader>
              <CardContent>
                <div className="space-y-3">
                  {frequencies.map((freq) => (
                    <div 
                      key={freq.key}
                      className={`flex items-center justify-between p-2 rounded-lg transition-colors ${
                        freq.monitored ? 'bg-slate-700/50' : 'bg-slate-800/30 opacity-60'
                      }`}
                    >
                      <div className="flex-1">
                        <div className="flex items-center gap-2">
                          <span className="text-sm text-white">{freq.name}</span>
                          {freq.monitored && (
                            <div className="w-2 h-2 rounded-full bg-green-400 animate-pulse" />
                          )}
                        </div>
                        <span className="text-xs text-slate-500">{freq.center_freq_mhz} MHz</span>
                      </div>
                      <Switch
                        checked={freq.monitored}
                        onCheckedChange={() => toggleFrequency(freq.key)}
                      />
                    </div>
                  ))}
                </div>
              </CardContent>
            </Card>

            {/* Signal Strength */}
            <Card className="bg-slate-800/50 border-slate-700/50">
              <CardHeader className="pb-3">
                <CardTitle className="text-white text-sm">Signal Strength</CardTitle>
              </CardHeader>
              <CardContent>
                <div className="space-y-4">
                  <div>
                    <div className="flex justify-between text-xs mb-1">
                      <span className="text-slate-400">433 MHz</span>
                      <span className="text-slate-300">-42 dB</span>
                    </div>
                    <Progress value={35} className="h-2" />
                  </div>
                  <div>
                    <div className="flex justify-between text-xs mb-1">
                      <span className="text-slate-400">2.4 GHz</span>
                      <span className="text-slate-300">-28 dB</span>
                    </div>
                    <Progress value={65} className="h-2" />
                  </div>
                  <div>
                    <div className="flex justify-between text-xs mb-1">
                      <span className="text-slate-400">5.8 GHz</span>
                      <span className="text-slate-300">-55 dB</span>
                    </div>
                    <Progress value={20} className="h-2" />
                  </div>
                </div>
              </CardContent>
            </Card>
          </div>
        </div>
      </main>

      {/* Footer */}
      <footer className="border-t border-slate-700/50 bg-slate-900/50 mt-auto">
        <div className="container mx-auto px-4 py-4">
          <div className="flex items-center justify-between text-xs text-slate-500">
            <div className="flex items-center gap-4">
              <span>Drone Detector v1.0</span>
              <Separator orientation="vertical" className="h-4 bg-slate-700" />
              <span>Raspberry Pi + RTL-SDR</span>
            </div>
            <div className="flex items-center gap-2">
              {isRunning ? (
                <><Wifi className="w-3 h-3 text-green-400" /> Connected</>
              ) : (
                <><WifiOff className="w-3 h-3 text-slate-500" /> Disconnected</>
              )}
            </div>
          </div>
        </div>
      </footer>

      <style jsx global>{`
        .custom-scrollbar::-webkit-scrollbar {
          width: 6px;
        }
        .custom-scrollbar::-webkit-scrollbar-track {
          background: rgba(30, 41, 59, 0.5);
          border-radius: 3px;
        }
        .custom-scrollbar::-webkit-scrollbar-thumb {
          background: rgba(100, 116, 139, 0.5);
          border-radius: 3px;
        }
        .custom-scrollbar::-webkit-scrollbar-thumb:hover {
          background: rgba(100, 116, 139, 0.8);
        }
      `}</style>
    </div>
  )
}
