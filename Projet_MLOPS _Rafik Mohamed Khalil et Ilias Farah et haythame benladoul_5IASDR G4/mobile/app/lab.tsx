import { useEffect, useState } from 'react';
import { ActivityIndicator, Pressable, StyleSheet, Text, TextInput, View } from 'react-native';
import { connectMobile, marketHistory, MobilePrediction, MobileSessionExpired, predictOnMobile } from '../src/api';

const modes = [['historical', 'Historique'], ['manual', 'Manuel'], ['whatif', 'What-If']] as const;
type Mode = typeof modes[number][0];
const amounts = new Intl.NumberFormat('fr-FR', { maximumFractionDigits: 3 });

export function MobileLab({ categories, token, onTokenChange }: {
  categories: string[];
  token: string;
  onTokenChange: (value: string) => void;
}) {
  const [category, setCategory] = useState(categories.includes('Actions') ? 'Actions' : categories[0] ?? '');
  const [dates, setDates] = useState<string[]>([]);
  const [date, setDate] = useState('');
  const [mode, setMode] = useState<Mode>('historical');
  const [subscriptions, setSubscriptions] = useState('');
  const [redemptions, setRedemptions] = useState('');
  const [code, setCode] = useState('');
  const [explain, setExplain] = useState('');
  const [running, setRunning] = useState(false);
  const [error, setError] = useState('');
  const [result, setResult] = useState<MobilePrediction | null>(null);
  const canRun = Boolean(date && (token || code.length === 6) && !running);

  useEffect(() => {
    if (!category) return;
    let current = true;
    setDates([]);
    setDate('');
    setError('');
    marketHistory(category, 12).then(({ rows }) => {
      if (!current) return;
      const published = (rows as { date: string }[]).map(row => row.date).reverse();
      setDates(published);
      setDate(published[0] ?? '');
    }).catch(() => { if (current) setError('Impossible de lire les dates publiées.'); });
    return () => { current = false; };
  }, [category]);

  async function run() {
    if (!canRun) return;
    setRunning(true);
    setError('');
    setResult(null);
    try {
      const session = token || await connectMobile(code);
      if (!token) {
        onTokenChange(session);
        setCode('');
      }
      const result = await predictOnMobile(session, {
        category, date, mode, explain,
        subscriptions_mad: subscriptions.replace(',', '.').trim(),
        redemptions_mad: redemptions.replace(',', '.').trim(),
      });
      setResult(result);
    } catch (cause) {
      if (cause instanceof MobileSessionExpired) onTokenChange('');
      setError(cause instanceof Error ? cause.message : 'Inférence indisponible.');
    } finally {
      setRunning(false);
    }
  }

  return <View style={s.stack}>
    {result && <View style={s.panel}>
      <Text style={s.accent}>Inférence reçue</Text>
      <Text style={s.result}>{amounts.format(result.predicted_net_flow_mad / 1e9)} Mds MAD</Text>
      <Text style={s.text}>{result.direction} · Risque {result.exceptional_outflow_score_uncalibrated ?? 'N/D'}</Text>
      <Text style={s.text}>Du {result.observation_date} au {result.target_date} · {result.model_version}</Text>
      {result.baseline && <Text style={s.text}>Initial : {amounts.format(result.baseline.predicted_net_flow_mad / 1e9)} Mds MAD</Text>}
      {result.explanation && <View style={s.stack}><Text style={s.accent}>{result.explanation.method.toUpperCase()}</Text>
        {result.explanation.available
          ? result.explanation.contributions?.slice(0, 5).map((row, i) => <Text key={i} style={s.text}>{row.name} · {amounts.format(row.value)}</Text>)
          : <Text style={s.text}>{result.explanation.reason}</Text>}</View>}
      <Text style={s.text}>Score expérimental non calibré.</Text>
    </View>}
    <View style={s.panel}>
      <Text style={s.heading}>Données et modèle</Text>
      <View style={s.chips}>{modes.map(([id, label]) => <Chip key={id} label={label} active={mode === id} onPress={() => setMode(id)} />)}</View>
      <Text style={s.label}>Catégorie OPCVM</Text>
      <View style={s.chips}>{categories.map(item => <Chip key={item} label={item} active={category === item} onPress={() => setCategory(item)} />)}</View>
      <Text style={s.label}>Date d’observation</Text>
      <View style={s.chips}>{dates.map(item => <Chip key={item} label={item} active={date === item} onPress={() => setDate(item)} />)}</View>
      {mode !== 'historical' && <>
        <Text style={s.label}>Souscriptions simulées · MAD</Text>
        <TextInput accessibilityLabel="Souscriptions simulées" keyboardType="decimal-pad" value={subscriptions} onChangeText={setSubscriptions}
          placeholder="Valeur publiée si vide" placeholderTextColor="#8FA6C2" style={s.input} />
        <Text style={s.label}>Rachats simulés · MAD</Text>
        <TextInput accessibilityLabel="Rachats simulés" keyboardType="decimal-pad" value={redemptions} onChangeText={setRedemptions}
          placeholder="Valeur publiée si vide" placeholderTextColor="#8FA6C2" style={s.input} />
      </>}
      <Text style={s.label}>Explication</Text>
      <View style={s.chips}>{[['', 'Calcul standard'], ['shap', 'SHAP'], ['lime', 'LIME']].map(([id, label]) =>
        <Chip key={label} label={label} active={explain === id} onPress={() => setExplain(id)} />)}</View>
      {token ? <Text style={s.accent}>Mobile connecté</Text> : <>
        <Text style={s.label}>Code à six chiffres</Text>
        <Text style={s.text}>Génère le code dans « Connecter le mobile » sur le PC.</Text>
        <TextInput accessibilityLabel="Code à six chiffres" keyboardType="number-pad" autoComplete="one-time-code"
          maxLength={6} placeholder="000000" placeholderTextColor="#8FA6C2" value={code}
          onChangeText={value => setCode(value.replace(/[^0-9]/g, '').slice(0, 6))} style={s.input} />
      </>}
      {!!error && <Text accessibilityRole="alert" style={s.error}>{error}</Text>}
      <Pressable accessibilityRole="button" disabled={!canRun}
        onPress={run} style={[s.action, !canRun && s.disabled]}>
        {running ? <ActivityIndicator color="#0b2832" /> : <Text style={s.actionText}>Lancer la prédiction →</Text>}
      </Pressable>
    </View>
  </View>;
}

function Chip({ label, active, onPress }: { label: string; active: boolean; onPress: () => void }) {
  return <Pressable accessibilityRole="button" accessibilityState={{ selected: active }}
    onPress={onPress} style={[s.chip, active && s.active]}><Text style={[s.text, active && s.accent]}>{label}</Text></Pressable>;
}

const s = StyleSheet.create({
  stack: { gap: 10 },
  panel: { padding: 15, gap: 9, backgroundColor: '#111C2D', borderColor: '#293B53', borderRadius: 16, borderWidth: 1 },
  heading: { color: '#EFF6FD', fontSize: 18, fontWeight: '800' },
  result: { color: '#F0FBFF', fontSize: 27, fontWeight: '800' },
  label: { color: '#D7E6F3', fontSize: 13, fontWeight: '700', marginTop: 5 },
  text: { color: '#AFBED3', fontSize: 12, lineHeight: 17 },
  chips: { flexDirection: 'row', flexWrap: 'wrap', gap: 6 },
  chip: { borderWidth: 1, borderColor: '#33455E', borderRadius: 8, paddingHorizontal: 8, paddingVertical: 7 },
  active: { backgroundColor: '#183F48', borderColor: '#367369' },
  accent: { color: '#4DF2D8', fontWeight: '700' },
  input: { color: '#EAF5FE', backgroundColor: '#1A2B43', borderColor: '#33455E', borderWidth: 1, borderRadius: 9, minHeight: 44, padding: 9 },
  error: { color: '#FFB49C', fontSize: 13 },
  action: { backgroundColor: '#4DF2D8', borderRadius: 9, padding: 13, alignItems: 'center' },
  actionText: { color: '#092E33', fontWeight: '800' },
  disabled: { opacity: .52 },
});
