import { useCallback, useEffect, useState } from 'react';
import { ActivityIndicator, Pressable, RefreshControl, ScrollView, StyleSheet, Text, View } from 'react-native';
import { SafeAreaView } from 'react-native-safe-area-context';
import { marketHistory, marketOverview, Overview } from '../src/api';
import { MobileLab } from './lab';

const tabs = [
  { name: 'Marché', icon: '⌂' },
  { name: 'Catégories', icon: '▤' },
  { name: 'Tester', icon: '◇' },
  { name: 'Sources', icon: '◎' },
] as const;
type Tab = typeof tabs[number]['name'];
type Point = { date: string; net_assets_mad: number };
type Category = Overview['by_category'][number];
const colors = ['#81F2C5', '#9AABFF', '#F4AC83', '#79CCF4', '#D5ABFF', '#E6D88F'];
const periods = [{ label: '12 publ.', count: 12 }, { label: '32 publ.', count: 32 }] as const;
const number = new Intl.NumberFormat('fr-FR', { maximumFractionDigits: 2 });
const integer = new Intl.NumberFormat('fr-FR', { maximumFractionDigits: 0 });
const dateText = (value: string, compact = false) =>
  new Intl.DateTimeFormat('fr-FR', {
    day: 'numeric', month: 'short', ...(compact ? {} : { year: 'numeric' }), timeZone: 'UTC',
  }).format(new Date(value));
const billions = (value: number) => number.format(value / 1e9);

export default function Home() {
  const [data, setData] = useState<Overview | null>(null);
  const [error, setError] = useState('');
  const [busy, setBusy] = useState(true);
  const [tab, setTab] = useState<Tab>('Marché');
  const [mobileToken, setMobileToken] = useState('');
  const [category, setCategory] = useState('Actions');
  const [period, setPeriod] = useState<number>(32);
  const [points, setPoints] = useState<Point[]>([]);
  const [historyStatus, setHistoryStatus] = useState<'loading' | 'ready' | 'error'>('loading');

  const load = useCallback(async () => {
    setBusy(true);
    setError('');
    try {
      setData(await marketOverview());
    } catch {
      setError('Impossible de charger la publication. Vérifie la connexion, puis réessaie.');
    } finally {
      setBusy(false);
    }
  }, []);

  useEffect(() => { void load(); }, [load]);

  useEffect(() => {
    let current = true;
    setHistoryStatus('loading');
    setPoints([]);
    marketHistory(category, period).then((result) => {
      if (!current) return;
      setPoints(result.rows ?? []);
      setHistoryStatus('ready');
    }).catch(() => { if (current) setHistoryStatus('error'); });
    return () => { current = false; };
  }, [category, period, data?.date]);

  const categories = [...(data?.by_category ?? [])].sort((a, b) => b.market_share_pct - a.market_share_pct);

  return (
    <SafeAreaView style={s.safe}>
      <View style={s.shell}>
        <View style={s.header}>
          <View style={s.brand}>
            <View style={s.logo}><Text style={s.logoText}>F</Text></View>
            <Text style={s.brandName}>FundFlow <Text style={s.mint}>AI</Text></Text>
          </View>
          <Pressable accessibilityRole="button" accessibilityLabel="Actualiser les données" onPress={load} style={s.refresh}>
            <Text style={s.refreshIcon}>↻</Text>
          </Pressable>
        </View>

        <ScrollView
          key={tab}
          style={s.scroll}
          contentContainerStyle={s.content}
          showsVerticalScrollIndicator={false}
          refreshControl={<RefreshControl refreshing={busy && !!data} onRefresh={load} tintColor="#81F2C5" />}
        >
          <Text accessibilityRole="header" style={s.title}>{tab === 'Marché' ? 'Marché OPCVM' : tab}</Text>
          <Text style={s.subtitle}>{data ? `Publication AMMC du ${dateText(data.date)}` : 'Publications OPCVM de l’AMMC'}</Text>

          {busy && !data && <ActivityIndicator style={s.loader} color="#81F2C5" />}
          {!!error && (
            <View style={s.panel}>
              <Text style={s.panelTitle}>Données indisponibles</Text>
              <Text style={s.body}>{error}</Text>
              <Pressable accessibilityRole="button" onPress={load} style={s.cta}><Text style={s.ctaText}>Réessayer</Text></Pressable>
            </View>
          )}

          {data && tab === 'Marché' && <>
            <View style={s.hero}>
              <View pointerEvents="none" style={s.orbit} />
              <View pointerEvents="none" style={s.innerOrbit} />
              <Text style={s.heroLabel}>Actifs nets agrégés</Text>
              <Text style={s.heroNumber}>{billions(data.net_assets_mad)}</Text>
              <Text style={s.heroUnit}>milliards de MAD</Text>
              <View style={s.heroDivider} />
              <Text style={s.heroDetail}>{integer.format(data.fund_count)} fonds · {data.categories} catégories</Text>
            </View>

            <View style={s.panel}>
              <Text style={s.label}>Flux net publié</Text>
              <Text style={[s.metric, data.net_flow_mad != null && data.net_flow_mad < 0 ? s.negative : s.mint]}>
                {data.net_flow_mad == null ? 'Indisponible' : `${billions(data.net_flow_mad)} Mds MAD`}
              </Text>
              <Text style={s.detail}>Souscriptions moins rachats</Text>
            </View>

            <View style={s.panel}>
              <View style={s.split}>
                <Text accessibilityRole="header" style={s.panelTitle}>Évolution des actifs</Text>
              </View>
              <Text style={s.detail}>{category} · milliards de MAD</Text>
              <View style={s.filters}>
                {periods.map((choice) => (
                  <Pressable key={choice.count} accessibilityRole="button" accessibilityState={{ selected: period === choice.count }}
                    onPress={() => setPeriod(choice.count)} style={[s.chip, period === choice.count && s.selectedChip]}>
                    <Text style={[s.chipText, period === choice.count && s.mint]}>{choice.label}</Text>
                  </Pressable>
                ))}
              </View>
              {historyStatus === 'loading' ? <ActivityIndicator color="#81F2C5" style={s.chartLoader} />
                : historyStatus === 'error' ? <Text style={s.body}>Historique indisponible.</Text>
                : <Trend points={points} />}
            </View>

            <View style={s.section}>
              <Text accessibilityRole="header" style={s.panelTitle}>Répartition du marché</Text>
              <Pressable accessibilityRole="button" onPress={() => setTab('Catégories')} hitSlop={8}>
                <Text style={s.link}>Tout voir ›</Text>
              </Pressable>
            </View>
            {categories.slice(0, 3).map((item, i) => <CategoryRow key={item.category} item={item} color={colors[i]} onPress={() => setTab('Catégories')} />)}
          </>}

          {data && tab === 'Catégories' && <>
            <View style={s.allocation} accessibilityLabel="Répartition des actifs nets par catégorie">
              {categories.map((item, i) => (
                <View key={item.category} style={{ flex: Math.max(0, item.market_share_pct), backgroundColor: colors[i % colors.length] }} />
              ))}
            </View>
            <Text style={s.detail}>Sélectionne une catégorie pour afficher son historique.</Text>
            {categories.map((item, i) => <CategoryRow key={item.category} item={item} color={colors[i % colors.length]} onPress={() => { setCategory(item.category); setTab('Marché'); }} />)}
          </>}

          {data && tab === 'Tester' && <MobileLab categories={categories.map(item => item.category)}
            token={mobileToken} onTokenChange={setMobileToken} />}

          {tab === 'Sources' && <View style={s.panel}>
            <Text style={s.label}>Source officielle</Text>
            <Text style={s.panelTitle}>Publications de l’AMMC</Text>
            <Text style={s.body}>Les chiffres proviennent des publications OPCVM de l’Autorité marocaine du marché des capitaux sur data.gov.ma.</Text>
            <Text style={s.detail}>Les montants résument le marché par catégorie financière.</Text>
          </View>}
        </ScrollView>

        <View style={s.nav}>
          {tabs.map(({ name, icon }) => (
            <Pressable key={name} accessibilityRole="tab" accessibilityState={{ selected: name === tab }}
              onPress={() => setTab(name)} style={s.navItem}>
              <View style={[s.navIconWrap, name === tab && s.navSelected]}>
                <Text style={[s.navIcon, name === tab && s.mint]}>{icon}</Text>
              </View>
              <Text style={[s.navText, name === tab && s.mint]}>{name}</Text>
            </Pressable>
          ))}
        </View>
      </View>
    </SafeAreaView>
  );
}

function CategoryRow({ item, color, onPress }: { item: Category; color: string; onPress: () => void }) {
  return <Pressable accessibilityRole="button" accessibilityLabel={item.category} onPress={onPress} style={s.category}>
    <View style={[s.categoryDot, { backgroundColor: color }]} />
    <View style={s.categoryText}>
      <Text style={s.categoryName}>{item.category}</Text>
      <Text style={s.detail}>{billions(item.net_assets_mad)} Mds MAD · {integer.format(item.fund_count)} fonds</Text>
    </View>
    <Text style={s.categoryShare}>{number.format(item.market_share_pct)} %</Text>
    <Text style={s.chevron}>›</Text>
  </Pressable>;
}

function Trend({ points }: { points: Point[] }) {
  const [width, setWidth] = useState(0);
  const rows = points.filter((point) => Number.isFinite(point.net_assets_mad));
  if (rows.length < 2) return <Text style={s.body}>Historique insuffisant.</Text>;
  const top = Math.max(...rows.map((row) => row.net_assets_mad));
  const bottom = Math.min(...rows.map((row) => row.net_assets_mad));
  const height = 92;
  const line = rows.map((row, i) => ({
    x: 3 + i * Math.max(0, width - 6) / (rows.length - 1),
    y: top === bottom ? height / 2 : 7 + (top - row.net_assets_mad) / (top - bottom) * (height - 14),
  }));
  const last = line[line.length - 1];

  return (
    <View style={s.chartBox} accessibilityLabel={`Historique de ${rows.length} publications. Minimum ${billions(bottom)}, maximum ${billions(top)} milliards de MAD.`}>
      <View style={s.chartArea}>
        <View style={s.axis}>
          <Text style={s.axisText}>{billions(top)}</Text>
          <Text style={s.axisText}>{billions(bottom)}</Text>
        </View>
        <View style={s.plot} onLayout={(event) => setWidth(event.nativeEvent.layout.width)}>
          {[7, 46, 85].map((y) => <View key={y} style={[s.gridline, { top: y }]} />)}
          {width > 0 && line.slice(1).map((point, i) => {
            const previous = line[i];
            const dx = point.x - previous.x;
            const dy = point.y - previous.y;
            const length = Math.hypot(dx, dy);
            return <View key={i} style={[s.segment, {
              left: (previous.x + point.x - length) / 2,
              top: (previous.y + point.y) / 2 - 1,
              width: length + 1,
              transform: [{ rotate: `${Math.atan2(dy, dx)}rad` }],
            }]} />;
          })}
          {width > 0 && <View style={[s.endpoint, { left: last.x - 4, top: last.y - 4 }]} />}
        </View>
      </View>
      <View style={s.chartDates}><Text style={s.axisText}>{dateText(rows[0].date, true)}</Text><Text style={s.axisText}>{dateText(rows[rows.length - 1].date, true)}</Text></View>
    </View>
  );
}

const s = StyleSheet.create({
  safe: { flex: 1, backgroundColor: '#090F1A' },
  shell: { flex: 1, width: '100%', maxWidth: 560, alignSelf: 'center' },
  header: { paddingHorizontal: 20, paddingVertical: 12, flexDirection: 'row', justifyContent: 'space-between', alignItems: 'center', borderBottomWidth: 1, borderColor: '#202C3C' },
  brand: { flexDirection: 'row', gap: 10, alignItems: 'center' },
  brandName: { color: '#F1F5F9', fontSize: 19, fontWeight: '800', letterSpacing: -0.6 },
  logo: { width: 33, height: 33, borderRadius: 10, alignItems: 'center', justifyContent: 'center', backgroundColor: '#81F2C5' },
  logoText: { fontSize: 21, fontWeight: '900', color: '#102D26' },
  refresh: { width: 44, height: 44, borderRadius: 12, borderWidth: 1, borderColor: '#2B394C', alignItems: 'center', justifyContent: 'center' },
  refreshIcon: { color: '#BAC9D8', fontSize: 25, lineHeight: 31 },
  scroll: { flex: 1 },
  content: { paddingHorizontal: 18, paddingTop: 22, paddingBottom: 24, gap: 12 },
  title: { color: '#F1F5F9', fontSize: 32, lineHeight: 38, fontWeight: '800', letterSpacing: -1.1 },
  subtitle: { color: '#A0B1C6', fontSize: 13, marginTop: -7, marginBottom: 3 },
  hero: { backgroundColor: '#153F49', borderRadius: 20, padding: 18, overflow: 'hidden', borderColor: '#285965', borderWidth: 1 },
  orbit: { position: 'absolute', right: -32, top: -49, width: 218, height: 218, borderRadius: 110, borderColor: '#45C7A0', borderWidth: 1.5 },
  innerOrbit: { position: 'absolute', right: -14, top: -31, width: 182, height: 182, borderRadius: 92, borderColor: '#45C7A0', borderWidth: 1.5 },
  heroLabel: { color: '#C0E3E9', fontSize: 14, fontWeight: '700' },
  heroNumber: { color: '#F0FBFF', fontSize: 49, lineHeight: 55, letterSpacing: -2.5, fontWeight: '800', fontVariant: ['tabular-nums'], marginTop: 4 },
  heroUnit: { color: '#8FFFF0', fontSize: 14, fontWeight: '700' },
  heroDivider: { height: 1, backgroundColor: '#36727A', marginVertical: 11 },
  heroDetail: { color: '#C0E3E9', fontSize: 13, fontWeight: '600' },
  panel: { backgroundColor: '#121C2B', borderColor: '#28364A', borderWidth: 1, borderRadius: 17, padding: 16, gap: 5 },
  label: { color: '#A8B9CD', fontSize: 13, fontWeight: '600' },
  metric: { fontSize: 24, fontWeight: '800', letterSpacing: -0.8 },
  negative: { color: '#FFB391' },
  mint: { color: '#81F2C5' },
  detail: { color: '#A4B4CA', fontSize: 12, lineHeight: 17 },
  body: { color: '#BAC9D8', fontSize: 14, lineHeight: 21, marginVertical: 6 },
  split: { flexDirection: 'row', alignItems: 'center', justifyContent: 'space-between' },
  section: { flexDirection: 'row', alignItems: 'center', justifyContent: 'space-between', gap: 12, marginTop: 6 },
  panelTitle: { color: '#F1F5F9', fontSize: 17, fontWeight: '800', letterSpacing: -0.35 },
  link: { color: '#81F2C5', fontSize: 13, fontWeight: '700' },
  filters: { flexDirection: 'row', gap: 7, marginTop: 8 },
  chip: { paddingVertical: 8, paddingHorizontal: 11, borderRadius: 8, borderWidth: 1, borderColor: '#304057' },
  selectedChip: { backgroundColor: '#1D3B39', borderColor: '#3B7C68' },
  chipText: { color: '#B5C2D3', fontSize: 12, fontWeight: '700' },
  loader: { marginTop: 20 },
  chartLoader: { height: 94 },
  chartBox: { marginTop: 10 },
  chartArea: { flexDirection: 'row', gap: 8 },
  axis: { width: 42, justifyContent: 'space-between', paddingVertical: 2 },
  axisText: { color: '#A4B4CA', fontSize: 11, fontVariant: ['tabular-nums'] },
  plot: { height: 92, position: 'relative', flex: 1 },
  gridline: { position: 'absolute', left: 0, right: 0, height: 1, backgroundColor: '#2A374C' },
  segment: { position: 'absolute', height: 2, backgroundColor: '#81F2C5', borderRadius: 2 },
  endpoint: { position: 'absolute', width: 8, height: 8, borderRadius: 4, backgroundColor: '#CEFFE9' },
  chartDates: { flexDirection: 'row', justifyContent: 'space-between', paddingLeft: 50, marginTop: 4 },
  allocation: { height: 10, borderRadius: 6, overflow: 'hidden', flexDirection: 'row', marginTop: 5 },
  category: { flexDirection: 'row', alignItems: 'center', gap: 9, padding: 13, backgroundColor: '#121C2B', borderRadius: 13, borderWidth: 1, borderColor: '#28364A' },
  categoryDot: { width: 8, height: 8, borderRadius: 4 },
  categoryText: { flex: 1, gap: 3 },
  categoryName: { color: '#E7EEF7', fontSize: 14, fontWeight: '700' },
  categoryShare: { color: '#F1F5F9', fontSize: 14, fontWeight: '800' },
  chevron: { color: '#A4B4CA', fontSize: 20 },
  nav: { backgroundColor: '#101A29', borderTopWidth: 1, borderColor: '#2A394D', flexDirection: 'row', paddingHorizontal: 4, paddingVertical: 6 },
  navItem: { paddingVertical: 4, alignItems: 'center', flex: 1, gap: 4 },
  navIconWrap: { width: 48, height: 28, alignItems: 'center', justifyContent: 'center', borderRadius: 9 },
  navSelected: { backgroundColor: '#1C3E38' },
  navIcon: { fontSize: 20, lineHeight: 26, color: '#A4B4CA' },
  navText: { fontSize: 11, fontWeight: '700', color: '#A4B4CA' },
  cta: { alignSelf: 'flex-start', paddingHorizontal: 14, paddingVertical: 10, backgroundColor: '#81F2C5', borderRadius: 9 },
  ctaText: { color: '#10372A', fontWeight: '800' },
});
