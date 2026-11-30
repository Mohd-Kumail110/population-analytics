import { LayoutDashboard, TrendingUp, GitCompare, Users, Sparkles, Database } from 'lucide-react'
import Overview from './Overview'
import Trends from './Trends'
import Comparison from './Comparison'
import Demographics from './Demographics'
import Predictions from './Predictions'
import Dataset from './Dataset'

export const pages = {
  overview: { label: 'Overview Dashboard', icon: LayoutDashboard, component: Overview },
  trends: { label: 'Population Trends', icon: TrendingUp, component: Trends },
  comparison: { label: 'Regional Comparison', icon: GitCompare, component: Comparison },
  demographics: { label: 'Demographic Analysis', icon: Users, component: Demographics },
  predictions: { label: 'AI Predictions', icon: Sparkles, component: Predictions },
  dataset: { label: 'Dataset Information', icon: Database, component: Dataset },
}
