'use client'

import { useState, useCallback } from 'react'
import { motion } from 'framer-motion'
import {
  Activity,
  ChevronDown,
  Droplets,
  Heart,
  Scale,
  Ruler,
  Pill,
  Save,
  CheckCircle2,
} from 'lucide-react'
import { clsx } from 'clsx'

/* ─────────────────────────────────────────
   Types
───────────────────────────────────────── */
export interface VitalSigns {
  blood_glucose_mgdl: string
  blood_glucose_type: 'fasting' | 'post_meal'
  hba1c_percent: string
  systolic_bp: string
  diastolic_bp: string
  weight_kg: string
  height_cm: string
  medications: string
}

type StatusLevel = 'normal' | 'concern' | 'critical' | null

interface VitalSignsPanelProps {
  onVitalsChange: (vitals: VitalSigns) => void
}

/* ─────────────────────────────────────────
   Status calculation helpers
───────────────────────────────────────── */
function glucoseStatus(
  value: string,
  type: 'fasting' | 'post_meal'
): StatusLevel {
  const v = parseFloat(value)
  if (isNaN(v) || value === '') return null
  if (type === 'fasting') {
    if (v < 100) return 'normal'
    if (v < 126) return 'concern'
    return 'critical'
  } else {
    if (v < 140) return 'normal'
    if (v < 200) return 'concern'
    return 'critical'
  }
}

function hba1cStatus(value: string): StatusLevel {
  const v = parseFloat(value)
  if (isNaN(v) || value === '') return null
  if (v < 5.7) return 'normal'
  if (v < 6.5) return 'concern'
  return 'critical'
}

function bpStatus(systolic: string, diastolic: string): StatusLevel {
  const s = parseFloat(systolic)
  const d = parseFloat(diastolic)
  if (isNaN(s) || isNaN(d) || systolic === '' || diastolic === '') return null
  if (s < 120 && d < 80) return 'normal'
  if (s >= 130 || d >= 80) return 'critical'
  return 'concern'
}

function bmiStatus(weight: string, height: string): StatusLevel {
  const w = parseFloat(weight)
  const h = parseFloat(height) / 100 // cm -> m
  if (isNaN(w) || isNaN(h) || h === 0 || weight === '' || height === '')
    return null
  const bmi = w / (h * h)
  if (bmi >= 18.5 && bmi < 25) return 'normal'
  if (bmi >= 25 && bmi < 30) return 'concern'
  if (bmi >= 30) return 'critical'
  return 'concern' // underweight
}

function calcBMI(weight: string, height: string): string | null {
  const w = parseFloat(weight)
  const h = parseFloat(height) / 100
  if (isNaN(w) || isNaN(h) || h === 0) return null
  return (w / (h * h)).toFixed(1)
}

/* ─────────────────────────────────────────
   StatusBadge
───────────────────────────────────────── */
function StatusBadge({ status }: { status: StatusLevel }) {
  if (!status) return null

  const config = {
    normal: {
      label: 'Normal',
      classes:
        'bg-green-100 text-green-700 border-green-200',
    },
    concern: {
      label: 'Watch',
      classes:
        'bg-amber-100 text-amber-700 border-amber-200',
    },
    critical: {
      label: 'High',
      classes:
        'bg-red-100 text-red-700 border-red-200',
    },
  }

  const cfg = config[status]
  return (
    <motion.span
      key={status}
      initial={{ opacity: 0, scale: 0.7 }}
      animate={{ opacity: 1, scale: 1 }}
      transition={{ duration: 0.2 }}
      className={clsx(
        'inline-flex items-center px-2 py-0.5 rounded-full text-[10px] font-bold border',
        cfg.classes
      )}
    >
      <span
        className={clsx(
          'w-1.5 h-1.5 rounded-full mr-1',
          status === 'normal'
            ? 'bg-green-500'
            : status === 'concern'
            ? 'bg-amber-500'
            : 'bg-red-500'
        )}
      />
      {cfg.label}
    </motion.span>
  )
}

/* ─────────────────────────────────────────
   Input Field wrapper
───────────────────────────────────────── */
interface FieldProps {
  label: string
  icon: React.ReactNode
  unit?: string
  status?: StatusLevel
  children: React.ReactNode
}

function Field({ label, icon, unit, status, children }: FieldProps) {
  return (
    <div className="space-y-1">
      <div className="flex items-center justify-between">
        <label className="flex items-center gap-1.5 text-xs font-semibold text-slate-600 uppercase tracking-wide">
          <span className="text-primary">{icon}</span>
          {label}
          {unit && (
            <span className="text-slate-400 font-normal normal-case tracking-normal ml-0.5">
              ({unit})
            </span>
          )}
        </label>
        <StatusBadge status={status ?? null} />
      </div>
      {children}
    </div>
  )
}

/* ─────────────────────────────────────────
   VitalSignsPanel
───────────────────────────────────────── */
const defaultVitals: VitalSigns = {
  blood_glucose_mgdl: '',
  blood_glucose_type: 'fasting',
  hba1c_percent: '',
  systolic_bp: '',
  diastolic_bp: '',
  weight_kg: '',
  height_cm: '',
  medications: '',
}

const inputClass =
  'w-full px-3 py-2 rounded-xl border border-medical-border bg-white/80 text-sm text-slate-700 ' +
  'placeholder:text-slate-300 focus:ring-2 focus:ring-primary/30 focus:border-primary ' +
  'transition-all duration-200'

const containerVariants = {
  hidden: {},
  visible: {
    transition: { staggerChildren: 0.07 },
  },
}

const itemVariants = {
  hidden: { opacity: 0, y: 12 },
  visible: { opacity: 1, y: 0, transition: { duration: 0.35 } },
}

export default function VitalSignsPanel({
  onVitalsChange,
}: VitalSignsPanelProps) {
  const [vitals, setVitals] = useState<VitalSigns>(defaultVitals)
  const [saved, setSaved] = useState(false)

  const update = useCallback(
    (key: keyof VitalSigns, value: string) => {
      setVitals((prev) => ({ ...prev, [key]: value }))
      setSaved(false)
    },
    []
  )

  const handleSave = () => {
    onVitalsChange(vitals)
    setSaved(true)
    setTimeout(() => setSaved(false), 2500)
  }

  const bmi = calcBMI(vitals.weight_kg, vitals.height_cm)

  return (
    <aside
      className="w-96 flex-shrink-0 h-full overflow-y-auto border-r border-medical-border bg-white/60 backdrop-blur-sm"
      style={{ boxShadow: '4px 0 24px 0 rgba(14, 165, 233, 0.07)' }}
    >
      <motion.div
        className="p-5 space-y-5"
        variants={containerVariants}
        initial="hidden"
        animate="visible"
      >
        {/* ── Panel header ── */}
        <motion.div
          variants={itemVariants}
          className="flex items-center gap-3 pb-4 border-b border-medical-border"
        >
          <div className="w-9 h-9 rounded-xl flex items-center justify-center bg-gradient-to-br from-primary to-secondary shadow-md">
            <Activity size={18} className="text-white" />
          </div>
          <div>
            <h2 className="text-base font-bold text-slate-800">My Vital Signs</h2>
            <p className="text-[11px] text-slate-400">
              Enter your readings for context-aware advice
            </p>
          </div>
        </motion.div>

        {/* ── Blood Glucose ── */}
        <motion.div variants={itemVariants}>
          <Field
            label="Blood Glucose"
            icon={<Droplets size={12} />}
            unit="mg/dL"
            status={glucoseStatus(
              vitals.blood_glucose_mgdl,
              vitals.blood_glucose_type
            )}
          >
            <input
              type="number"
              min={0}
              max={600}
              placeholder="e.g. 95"
              value={vitals.blood_glucose_mgdl}
              onChange={(e) => update('blood_glucose_mgdl', e.target.value)}
              className={inputClass}
            />
          </Field>
        </motion.div>

        {/* ── Glucose type ── */}
        <motion.div variants={itemVariants}>
          <Field
            label="Glucose Reading Type"
            icon={<ChevronDown size={12} />}
          >
            <div className="relative">
              <select
                value={vitals.blood_glucose_type}
                onChange={(e) =>
                  update(
                    'blood_glucose_type',
                    e.target.value as 'fasting' | 'post_meal'
                  )
                }
                className={clsx(inputClass, 'appearance-none pr-8 cursor-pointer')}
              >
                <option value="fasting">Fasting (before eating)</option>
                <option value="post_meal">Post-Meal (2 hrs after eating)</option>
              </select>
              <ChevronDown
                size={14}
                className="absolute right-3 top-1/2 -translate-y-1/2 text-slate-400 pointer-events-none"
              />
            </div>
          </Field>
        </motion.div>

        {/* ── HbA1c ── */}
        <motion.div variants={itemVariants}>
          <Field
            label="HbA1c"
            icon={<Activity size={12} />}
            unit="%"
            status={hba1cStatus(vitals.hba1c_percent)}
          >
            <input
              type="number"
              step="0.1"
              min={0}
              max={20}
              placeholder="e.g. 6.2"
              value={vitals.hba1c_percent}
              onChange={(e) => update('hba1c_percent', e.target.value)}
              className={inputClass}
            />
          </Field>
        </motion.div>

        {/* ── Blood Pressure ── */}
        <motion.div variants={itemVariants}>
          <Field
            label="Blood Pressure"
            icon={<Heart size={12} />}
            unit="mmHg"
            status={bpStatus(vitals.systolic_bp, vitals.diastolic_bp)}
          >
            <div className="flex items-center gap-2">
              <input
                type="number"
                min={60}
                max={250}
                placeholder="Systolic"
                value={vitals.systolic_bp}
                onChange={(e) => update('systolic_bp', e.target.value)}
                className={clsx(inputClass, 'flex-1')}
              />
              <span className="text-slate-400 font-semibold text-lg">/</span>
              <input
                type="number"
                min={40}
                max={150}
                placeholder="Diastolic"
                value={vitals.diastolic_bp}
                onChange={(e) => update('diastolic_bp', e.target.value)}
                className={clsx(inputClass, 'flex-1')}
              />
            </div>
            {vitals.systolic_bp && vitals.diastolic_bp && (
              <p className="text-[11px] text-slate-400 mt-1 text-right">
                {vitals.systolic_bp}/{vitals.diastolic_bp} mmHg
              </p>
            )}
          </Field>
        </motion.div>

        {/* ── Weight ── */}
        <motion.div variants={itemVariants}>
          <Field
            label="Weight"
            icon={<Scale size={12} />}
            unit="kg"
            status={bmiStatus(vitals.weight_kg, vitals.height_cm)}
          >
            <input
              type="number"
              step="0.1"
              min={10}
              max={500}
              placeholder="e.g. 72.5"
              value={vitals.weight_kg}
              onChange={(e) => update('weight_kg', e.target.value)}
              className={inputClass}
            />
          </Field>
        </motion.div>

        {/* ── Height ── */}
        <motion.div variants={itemVariants}>
          <Field
            label="Height"
            icon={<Ruler size={12} />}
            unit="cm"
          >
            <input
              type="number"
              min={50}
              max={250}
              placeholder="e.g. 170"
              value={vitals.height_cm}
              onChange={(e) => update('height_cm', e.target.value)}
              className={inputClass}
            />
          </Field>
        </motion.div>

        {/* ── BMI display ── */}
        {bmi && (
          <motion.div
            variants={itemVariants}
            className="flex items-center justify-between px-4 py-2.5 rounded-xl bg-gradient-to-r from-sky-50 to-teal-50 border border-sky-100"
          >
            <span className="text-xs font-semibold text-slate-600">
              Calculated BMI
            </span>
            <div className="flex items-center gap-2">
              <span className="text-base font-bold text-slate-800">{bmi}</span>
              <StatusBadge status={bmiStatus(vitals.weight_kg, vitals.height_cm)} />
            </div>
          </motion.div>
        )}

        {/* ── Medications ── */}
        <motion.div variants={itemVariants}>
          <Field
            label="Current Medications"
            icon={<Pill size={12} />}
          >
            <textarea
              rows={3}
              placeholder="e.g. Metformin 500mg, Glipizide 5mg, Lisinopril 10mg"
              value={vitals.medications}
              onChange={(e) => update('medications', e.target.value)}
              className={clsx(inputClass, 'no-resize leading-relaxed')}
            />
            <p className="text-[10px] text-slate-400 mt-1">
              Separate multiple medications with commas
            </p>
          </Field>
        </motion.div>

        {/* ── Save button ── */}
        <motion.div variants={itemVariants} className="pt-1 pb-2">
          <motion.button
            onClick={handleSave}
            whileHover={{ scale: 1.02 }}
            whileTap={{ scale: 0.97 }}
            className={clsx(
              'w-full flex items-center justify-center gap-2 py-3 px-6 rounded-2xl font-semibold text-sm text-white transition-all duration-300',
              saved
                ? 'bg-status-normal shadow-md'
                : 'bg-gradient-to-r from-primary to-secondary shadow-glass hover:shadow-glass-md'
            )}
          >
            {saved ? (
              <>
                <CheckCircle2 size={16} />
                Vitals Updated!
              </>
            ) : (
              <>
                <Save size={16} />
                Update Vitals
              </>
            )}
          </motion.button>
        </motion.div>

        {/* ── Reference guide ── */}
        <motion.div
          variants={itemVariants}
          className="p-4 rounded-2xl bg-gradient-to-br from-sky-50 to-teal-50 border border-sky-100 space-y-2"
        >
          <p className="text-[11px] font-bold text-slate-600 uppercase tracking-wide mb-2">
            Quick Reference
          </p>
          {[
            { label: 'Fasting Glucose', values: '<100 mg/dL normal' },
            { label: 'HbA1c Target', values: '<7% for most adults' },
            { label: 'Blood Pressure', values: '<120/80 mmHg ideal' },
            { label: 'Healthy BMI', values: '18.5 – 24.9' },
          ].map((ref) => (
            <div key={ref.label} className="flex justify-between text-[11px]">
              <span className="text-slate-500 font-medium">{ref.label}</span>
              <span className="text-primary font-semibold">{ref.values}</span>
            </div>
          ))}
        </motion.div>
      </motion.div>
    </aside>
  )
}
