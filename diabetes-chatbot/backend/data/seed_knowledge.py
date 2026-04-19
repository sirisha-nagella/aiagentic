"""
Seed ChromaDB with comprehensive diabetes medical knowledge.
Used when PubMed Central is not reachable.
Knowledge is based on ADA Standards of Care and established clinical guidelines.
"""
import sys
import os
sys.path.insert(0, os.path.join(os.path.dirname(__file__), '..', '..'))

from backend.rag.vector_store import DiabetesVectorStore

DIABETES_KNOWLEDGE = [
    {
        "pmid": "ADA2024-001",
        "title": "Classification and Diagnosis of Diabetes",
        "authors": "American Diabetes Association",
        "year": "2024",
        "journal": "Diabetes Care",
        "text": """Diabetes mellitus is classified into four main types: Type 1, Type 2, gestational diabetes, and other specific types.
Type 1 diabetes results from autoimmune destruction of pancreatic beta cells, leading to absolute insulin deficiency.
Type 2 diabetes, the most common form, is characterized by insulin resistance and progressive insulin secretory deficiency.
Diagnostic criteria include: fasting plasma glucose ≥126 mg/dL, 2-hour plasma glucose ≥200 mg/dL during OGTT,
HbA1c ≥6.5%, or random plasma glucose ≥200 mg/dL with symptoms of hyperglycemia.
Prediabetes is defined as impaired fasting glucose (100-125 mg/dL), impaired glucose tolerance (140-199 mg/dL), or HbA1c 5.7-6.4%.
Early identification and intervention in prediabetes can prevent or delay progression to Type 2 diabetes.""",
    },
    {
        "pmid": "ADA2024-002",
        "title": "Blood Glucose Monitoring and Targets",
        "authors": "American Diabetes Association",
        "year": "2024",
        "journal": "Diabetes Care",
        "text": """Blood glucose monitoring is essential for diabetes management. Target glucose levels for most adults with diabetes:
Fasting/preprandial: 80-130 mg/dL. Peak postprandial (1-2 hours after meals): <180 mg/dL.
HbA1c target for most non-pregnant adults: <7.0%. Less stringent (<8%) for older adults with comorbidities.
More stringent targets (<6.5%) may be appropriate for some patients if safely achievable without hypoglycemia.
Continuous glucose monitoring (CGM) is recommended for all adults with type 1 diabetes and many with type 2 on insulin.
Time in range (TIR) goal: >70% of readings between 70-180 mg/dL. Time below range (<70 mg/dL): <4%. Time above range (>250 mg/dL): <5%.
Hypoglycemia is defined as blood glucose <70 mg/dL (Level 1), <54 mg/dL (Level 2), or altered mental status (Level 3).
Hyperglycemia above 250 mg/dL requires assessment for diabetic ketoacidosis especially in Type 1 diabetes.""",
    },
    {
        "pmid": "ADA2024-003",
        "title": "HbA1c Testing and Glycemic Control",
        "authors": "American Diabetes Association",
        "year": "2024",
        "journal": "Diabetes Care",
        "text": """Hemoglobin A1c (HbA1c) reflects average blood glucose over the preceding 2-3 months and is the primary metric for glycemic management.
Each 1% reduction in HbA1c reduces risk of microvascular complications by approximately 37%.
HbA1c interpretation: <5.7% normal, 5.7-6.4% prediabetes, 6.5-7.0% diabetes (well-controlled), 7.1-8.0% suboptimal,
8.1-9.0% poor control, >9.0% very poor control.
HbA1c should be measured at least twice yearly in patients meeting treatment goals, quarterly when not at goal.
Conditions that affect red blood cell turnover (hemolytic anemia, recent blood transfusion) can falsely alter HbA1c.
Estimated average glucose (eAG) formula: eAG (mg/dL) = 28.7 × HbA1c − 46.7.
For example, HbA1c 7.0% corresponds to eAG of approximately 154 mg/dL.""",
    },
    {
        "pmid": "ADA2024-004",
        "title": "Pharmacological Treatment of Type 2 Diabetes",
        "authors": "American Diabetes Association",
        "year": "2024",
        "journal": "Diabetes Care",
        "text": """Metformin remains the preferred initial medication for most patients with type 2 diabetes due to its efficacy, safety, low cost, and potential cardiovascular benefits.
It should be used with caution or avoided when eGFR <30 mL/min/1.73m².
GLP-1 receptor agonists (liraglutide, semaglutide, dulaglutide) reduce HbA1c, promote weight loss, and provide cardiovascular and renal protection.
SGLT2 inhibitors (empagliflozin, dapagliflozin, canagliflozin) reduce glucose by urinary excretion, lower blood pressure, reduce weight, and provide heart failure and renal benefits.
DPP-4 inhibitors (sitagliptin, linagliptin) are weight-neutral and well-tolerated with low hypoglycemia risk.
Sulfonylureas (glipizide, glimepiride) are effective and inexpensive but carry hypoglycemia risk and modest weight gain.
Insulin therapy may be initiated at any stage; basal insulin (glargine, detemir, degludec) is preferred as initial insulin.
Combination therapy is often needed as type 2 diabetes is progressive.""",
    },
    {
        "pmid": "ADA2024-005",
        "title": "Insulin Therapy in Diabetes",
        "authors": "American Diabetes Association",
        "year": "2024",
        "journal": "Diabetes Care",
        "text": """Insulin is the most effective glucose-lowering medication and is essential for type 1 diabetes.
Types of insulin: rapid-acting (lispro, aspart, glulisine) onset 15 min, peak 1-2h, duration 3-5h.
Short-acting (regular) onset 30-60 min, peak 2-4h, duration 5-8h. Intermediate (NPH) onset 2-4h, peak 4-12h, duration 12-18h.
Long-acting (glargine, detemir) onset 1-2h, no pronounced peak, duration 18-24h.
Ultra-long acting (degludec) duration >42h. Typical starting basal insulin dose: 10 units or 0.1-0.2 units/kg/day.
Basal-bolus regimen: long-acting insulin once daily plus rapid-acting with meals.
Insulin-to-carb ratio: typically 1 unit per 10-15g carbohydrates. Correction factor: typically 1 unit drops glucose by 50 mg/dL.
Injection sites: abdomen (fastest absorption), thigh, buttocks, upper arm. Rotate sites to prevent lipohypertrophy.
Store opened insulin vials/pens at room temperature up to 28-30 days; unopened refrigerated.""",
    },
    {
        "pmid": "ADA2024-006",
        "title": "Hypertension Management in Diabetes",
        "authors": "American Diabetes Association",
        "year": "2024",
        "journal": "Diabetes Care",
        "text": """Hypertension is a common comorbidity of diabetes and a major risk factor for cardiovascular disease and microvascular complications.
Blood pressure target for most people with diabetes: <130/80 mmHg.
Blood pressure categories: Normal <120/80 mmHg. Elevated 120-129/<80 mmHg.
Stage 1 hypertension 130-139/80-89 mmHg. Stage 2 hypertension ≥140/90 mmHg.
ACE inhibitors or ARBs are preferred first-line agents, especially with albuminuria or CKD.
These medications provide renoprotection independent of blood pressure lowering.
Thiazide diuretics, calcium channel blockers, and beta-blockers are effective second-line agents.
Lifestyle modifications: weight loss (5-10% reduces BP 5 mmHg), DASH diet, reduce sodium to <2.3g/day,
regular aerobic exercise (150 min/week), limit alcohol, quit smoking.
Multiple antihypertensive agents are often required to achieve target blood pressure.""",
    },
    {
        "pmid": "ADA2024-007",
        "title": "Diabetic Kidney Disease",
        "authors": "American Diabetes Association",
        "year": "2024",
        "journal": "Diabetes Care",
        "text": """Diabetic kidney disease (DKD) affects approximately 20-40% of people with diabetes and is the leading cause of end-stage renal disease.
Screening: annual urine albumin-to-creatinine ratio (UACR) and eGFR estimation.
Stages of albuminuria: Normal <30 mg/g, Moderately increased (A2) 30-300 mg/g, Severely increased (A3) >300 mg/g.
eGFR stages: G1 ≥90, G2 60-89, G3a 45-59, G3b 30-44, G4 15-29, G5 <15 mL/min/1.73m².
SGLT2 inhibitors (empagliflozin, dapagliflozin, canagliflozin) slow progression of DKD and reduce risk of ESKD.
ACE inhibitors and ARBs reduce proteinuria and slow renal progression in patients with albuminuria.
Finerenone (non-steroidal MRA) reduces risk of kidney disease progression and cardiovascular events.
Protein intake: 0.8 g/kg/day recommended (not lower). Avoid NSAIDs, contrast dye when eGFR <30.
Metformin dose reduction when eGFR 30-45, discontinue if eGFR <30.""",
    },
    {
        "pmid": "ADA2024-008",
        "title": "Diabetic Neuropathy",
        "authors": "American Diabetes Association",
        "year": "2024",
        "journal": "Diabetes Care",
        "text": """Diabetic peripheral neuropathy (DPN) affects up to 50% of people with diabetes. It is the most common complication.
Symptoms: burning, tingling, numbness, pain in feet and legs, often worse at night.
Diagnosis: clinical exam with monofilament testing (10-g Semmes-Weinstein), vibration perception, ankle reflexes.
Screening: all patients with type 2 diabetes at diagnosis; type 1 after 5 years; annually thereafter.
Tight glycemic control is the only strategy that prevents or delays DPN in type 1; moderately effective in type 2.
Pain management options: pregabalin (FDA-approved), duloxetine (FDA-approved), gabapentin, tricyclic antidepressants.
Autonomic neuropathy: gastroparesis (nausea, vomiting, early satiety), orthostatic hypotension, cardiac denervation.
Foot care: daily inspection, moisturize dry skin, cut nails straight, wear well-fitting shoes, avoid barefoot walking.
Diabetic foot ulcers are the leading cause of non-traumatic lower extremity amputations worldwide.
Annual comprehensive foot exam essential: pulses, sensation, skin integrity, deformities.""",
    },
    {
        "pmid": "ADA2024-009",
        "title": "Diabetic Retinopathy and Eye Care",
        "authors": "American Diabetes Association",
        "year": "2024",
        "journal": "Diabetes Care",
        "text": """Diabetic retinopathy is the most common cause of new cases of blindness in adults aged 20-74 years.
Classification: Non-proliferative DR (mild, moderate, severe) and proliferative DR (PDR).
Diabetic macular edema (DME) can occur at any stage and is the most common cause of visual loss.
Screening: type 1 — initial within 5 years of diagnosis, then annually. Type 2 — at diagnosis, then annually.
More frequent exams (every 6 months) for moderate-severe NPDR.
Anti-VEGF injections (ranibizumab, aflibercept, bevacizumab) are first-line treatment for center-involving DME.
Panretinal laser photocoagulation for high-risk proliferative DR. Vitrectomy for advanced PDR.
Intensive glycemic control reduces risk of development and progression of retinopathy by ~27%.
Blood pressure control also critical — each 10 mmHg reduction in systolic BP reduces DR progression by ~35%.
Fenofibrate (lipid-lowering) has been shown to slow DR progression in type 2 diabetes.""",
    },
    {
        "pmid": "ADA2024-010",
        "title": "Nutrition Therapy for Diabetes",
        "authors": "American Diabetes Association",
        "year": "2024",
        "journal": "Diabetes Care",
        "text": """Medical nutrition therapy (MNT) is fundamental to diabetes management and should be individualized.
Carbohydrates: quality and quantity both matter. Emphasize non-starchy vegetables, legumes, whole fruits, whole grains, dairy.
Limit refined grains, sugar-sweetened beverages, added sugars, and highly processed foods.
Carbohydrate counting: 45-60g per meal typical target. Low-carb diets (20-50g/day) can improve glucose in short term.
Glycemic index foods: choose low-GI options (legumes, non-starchy vegetables, most fruits) over high-GI (white bread, sugary foods).
Protein: 15-20% of calories. Fat: emphasize unsaturated (olive oil, nuts, avocado), minimize saturated and trans fats.
Mediterranean diet, DASH diet, and vegetarian/vegan diets all supported by evidence.
Sodium: <2300 mg/day; <1500 mg if hypertension.
Alcohol: moderate amounts (1 drink/day women, 2 drinks/day men) acceptable; can cause hypoglycemia especially with insulin or sulfonylureas.
Artificial sweeteners: acceptable as sugar substitutes, but use in moderation.
Weight loss of 5-10% in overweight adults significantly improves glycemic control.""",
    },
    {
        "pmid": "ADA2024-011",
        "title": "Physical Activity and Exercise in Diabetes",
        "authors": "American Diabetes Association",
        "year": "2024",
        "journal": "Diabetes Care",
        "text": """Regular physical activity is a cornerstone of diabetes prevention and management.
Recommendations: 150+ minutes/week of moderate-intensity aerobic activity (brisk walking, cycling, swimming).
Or 75 minutes/week vigorous-intensity. Spread over at least 3 days; no more than 2 consecutive days without exercise.
Resistance training: 2-3 times/week on non-consecutive days. Improves insulin sensitivity and muscle mass.
Exercise lowers blood glucose: aerobic exercise increases glucose uptake via insulin-independent pathways.
Pre-exercise glucose: ideally 100-180 mg/dL. Below 100 — eat 15-30g carbs before exercising.
Above 250 with ketones: avoid exercise. Above 300 without ketones: use caution.
Post-exercise hypoglycemia can occur up to 24 hours later, especially with intense or prolonged exercise.
Reduce insulin doses and/or increase carb intake for planned exercise.
CGM or frequent glucose checks recommended around exercise.
Benefits: improved HbA1c (average reduction 0.7%), insulin sensitivity, weight, blood pressure, lipids, mood, cardiovascular fitness.""",
    },
    {
        "pmid": "ADA2024-012",
        "title": "Cardiovascular Disease and Risk Management",
        "authors": "American Diabetes Association",
        "year": "2024",
        "journal": "Diabetes Care",
        "text": """Cardiovascular disease is the leading cause of morbidity and mortality in people with diabetes.
Diabetes doubles the risk of cardiovascular events. People with diabetes have equivalent risk to those who have had a prior MI.
10-year ASCVD risk calculation recommended for all patients aged 40-75 without established CVD.
Statin therapy: moderate-intensity for age 40-75; high-intensity if additional risk factors or established ASCVD.
LDL-C targets: <100 mg/dL for most; <70 mg/dL for established ASCVD.
Aspirin 75-162 mg/day for secondary prevention (established ASCVD). Not recommended for primary prevention without high CVD risk.
GLP-1 agonists with proven CV benefit: liraglutide, semaglutide, albiglutide, dulaglutide.
SGLT2 inhibitors with proven CV benefit: empagliflozin, canagliflozin, dapagliflozin — especially beneficial in heart failure.
Blood pressure: target <130/80 mmHg. ACE inhibitors/ARBs preferred.
Smoking cessation: most important modifiable risk factor. Increases CVD risk by 2-4 fold.
Antiplatelet therapy, anticoagulation for atrial fibrillation per guidelines.""",
    },
    {
        "pmid": "ADA2024-013",
        "title": "Hypoglycemia Prevention and Management",
        "authors": "American Diabetes Association",
        "year": "2024",
        "journal": "Diabetes Care",
        "text": """Hypoglycemia is the main limiting factor in achieving glycemic targets and can be life-threatening.
Levels: Level 1 (glucose alert) 54-70 mg/dL; Level 2 (clinically significant) <54 mg/dL; Level 3 (severe) — altered consciousness.
Symptoms: shakiness, sweating, palpitations, anxiety, hunger, pallor (adrenergic); confusion, drowsiness, difficulty speaking (neuroglycopenic).
Rule of 15: 15g fast-acting carbohydrates (4 oz juice, 3-4 glucose tablets, 1 tbsp honey) → recheck in 15 min. Repeat if still <70.
Once >70 mg/dL: eat regular meal/snack.
Severe hypoglycemia: glucagon (injectable or nasal) or IV dextrose; cannot self-treat.
Hypoglycemia unawareness: loss of adrenergic warning symptoms due to recurrent hypoglycemia. Prevent by avoiding glucose <70.
Prevention: consistent meal timing, appropriate medication doses, glucose check before driving or exercise.
Nocturnal hypoglycemia: 12-2 AM check; bedtime snack if <130 mg/dL for those on insulin.
Medications most likely to cause hypoglycemia: insulin, sulfonylureas (glipizide, glyburide), meglitinides (repaglinide).""",
    },
    {
        "pmid": "ADA2024-014",
        "title": "Type 1 Diabetes Management",
        "authors": "American Diabetes Association",
        "year": "2024",
        "journal": "Diabetes Care",
        "text": """Type 1 diabetes requires insulin therapy for survival. Multiple daily injections (MDI) or continuous subcutaneous insulin infusion (CSII/pump).
Closed-loop insulin delivery systems (hybrid closed-loop, artificial pancreas) achieve superior time-in-range.
Carbohydrate counting is essential for mealtime insulin dosing in type 1 diabetes.
Insulin-to-carb ratio and correction factor should be individualized and reviewed regularly.
Celiac disease screening at diagnosis and periodically (affects 5-10% of type 1 patients).
Thyroid disease screening: anti-TPO antibodies at diagnosis; TSH annually.
Sick day rules: NEVER stop insulin during illness. Check glucose every 2-4 hours. Check ketones if glucose >250.
Drink plenty of fluids. Contact provider if unable to keep fluids down or ketones are moderate/high.
DKA prevention: insulin must always be taken even when not eating. Always have insulin supply.
Immunizations: flu vaccine annually; pneumococcal vaccine; COVID-19 as recommended.
Technology: CGM dramatically improves outcomes. Flash glucose monitoring (FreeStyle Libre) alternative option.""",
    },
    {
        "pmid": "ADA2024-015",
        "title": "Gestational Diabetes Mellitus",
        "authors": "American Diabetes Association",
        "year": "2024",
        "journal": "Diabetes Care",
        "text": """Gestational diabetes mellitus (GDM) complicates 5-9% of pregnancies and increases risk of complications.
Screening: universal at 24-28 weeks gestation with 75g OGTT (ADA) or 2-step screen (ACOG).
Diagnostic thresholds: fasting ≥92 mg/dL, 1-hour ≥180 mg/dL, 2-hour ≥153 mg/dL (any one value diagnostic).
Glucose targets in pregnancy: fasting <95 mg/dL, 1-hour postprandial <140 mg/dL, 2-hour postprandial <120 mg/dL.
Treatment: MNT first-line; insulin when targets not met (preferred — does not cross placenta).
Metformin and glyburide may be used but cross the placenta; long-term safety data limited.
Complications: macrosomia, birth injury, neonatal hypoglycemia, cesarean delivery, preeclampsia.
Postpartum: 75g OGTT at 4-12 weeks postpartum; 40-60% risk of developing type 2 diabetes within 10 years.
Breastfeeding recommended — reduces maternal and infant risk of type 2 diabetes.
Contraception counseling important; pre-conception counseling for future pregnancies.""",
    },
    {
        "pmid": "ADA2024-016",
        "title": "Lipid Management in Diabetes",
        "authors": "American Diabetes Association",
        "year": "2024",
        "journal": "Diabetes Care",
        "text": """Dyslipidemia in diabetes typically presents as elevated triglycerides, low HDL, and small dense LDL particles.
Fasting lipid panel at diagnosis and periodically thereafter (every 1-2 years if at goal, annually if not).
LDL targets: <100 mg/dL for most; <70 mg/dL for established ASCVD or high risk.
HDL target: >40 mg/dL in men, >50 mg/dL in women.
Triglycerides target: <150 mg/dL; >500 mg/dL risk of pancreatitis — treat with fibrates or omega-3 fatty acids.
Statins: moderate-intensity (atorvastatin 10-20mg, rosuvastatin 5-10mg) for all with diabetes aged 40-75.
High-intensity (atorvastatin 40-80mg, rosuvastatin 20-40mg) for established ASCVD or multiple risk factors.
Ezetimibe added if LDL not at goal on maximal statin. PCSK9 inhibitors for very high risk.
Fenofibrate: reduces triglycerides, modestly raises HDL; some evidence for retinopathy benefit.
Dietary advice: reduce saturated fat to <7% of calories, eliminate trans fats, increase soluble fiber, plant stanols.""",
    },
    {
        "pmid": "ADA2024-017",
        "title": "Diabetes Technology: CGM and Insulin Pumps",
        "authors": "American Diabetes Association",
        "year": "2024",
        "journal": "Diabetes Care",
        "text": """Continuous glucose monitoring (CGM) measures interstitial glucose every 1-5 minutes.
Types: real-time CGM (rtCGM) provides continuous readings and alerts; intermittently scanned (isCGM/Flash) requires scanning.
Benefits: reduces HbA1c by 0.3-0.5%, reduces hypoglycemia by 38%, improves time in range.
CGM recommended for all adults with type 1 diabetes and for type 2 on multiple daily insulin injections.
Calibration: some CGMs require fingerstick calibration (Dexcom G6, G7 do not; FreeStyle Libre does not).
Insulin pumps (CSII): deliver basal insulin continuously with bolus doses for meals.
Advantages over MDI: more flexible dosing, precise basal rates, reduced injection burden.
Hybrid closed-loop (automated insulin delivery): CGM + pump algorithm adjusts basal insulin automatically.
Examples: MiniMed 770G, Tandem Control-IQ, Omnipod 5. Achieve TIR >70% in most users.
Smart insulin pens track dose timing and amount; compatible with apps for dose decision support.
CGM alarms: low glucose alert (typically 70-80 mg/dL), high glucose alert (typically 250 mg/dL), rate of change arrows.""",
    },
    {
        "pmid": "ADA2024-018",
        "title": "Mental Health and Diabetes Distress",
        "authors": "American Diabetes Association",
        "year": "2024",
        "journal": "Diabetes Care",
        "text": """People with diabetes have 2-3 times the prevalence of depression compared to the general population.
Diabetes distress: emotional burden of living with and managing diabetes — affects 20-30% of people with diabetes.
Screening: PHQ-2/PHQ-9 for depression, GAD-7 for anxiety, DDS (Diabetes Distress Scale).
Depression significantly worsens glycemic outcomes; treatment of depression improves HbA1c.
Cognitive behavioral therapy (CBT) and diabetes-specific psychotherapy are effective.
Antidepressants (SSRIs, SNRIs) are effective; consider metabolic effects.
Disordered eating: higher prevalence in people with diabetes. Insulin omission for weight loss ("diabulimia") very harmful.
Sleep: poor sleep worsens insulin resistance and glucose control. Screen for sleep apnea (common in type 2 obesity).
Resilience factors: social support, problem-solving skills, diabetes education, continuous care.
Diabetes self-management education and support (DSMES): crucial at diagnosis, annually, transitions, complications.
Peer support programs improve outcomes in type 2 diabetes.""",
    },
    {
        "pmid": "ADA2024-019",
        "title": "Weight Management and Obesity in Type 2 Diabetes",
        "authors": "American Diabetes Association",
        "year": "2024",
        "journal": "Diabetes Care",
        "text": """Obesity affects >80% of people with type 2 diabetes and drives insulin resistance.
5% weight loss improves glycemic control; 10-15% can achieve remission in early type 2 diabetes.
Weight loss approaches: lifestyle (most sustainable), pharmacotherapy, metabolic surgery.
Calorie deficit of 500-1000 kcal/day → 1-2 lbs/week weight loss.
Very low calorie diets (500-800 kcal/day) can achieve rapid weight loss and diabetes remission under supervision.
GLP-1 agonists: semaglutide (Ozempic/Wegovy) achieves 12-15% weight loss; tirzepatide (GIP/GLP-1) achieves 20-22%.
Bariatric surgery: most effective long-term weight loss for BMI ≥35; 50-80% achieve T2DM remission.
Bariatric surgery types: Roux-en-Y gastric bypass, sleeve gastrectomy, biliopancreatic diversion.
Post-surgery: risk of hypoglycemia, nutritional deficiencies (B12, iron, calcium, vitamin D).
Weight regain common without behavioral support; continued medication and follow-up essential.
BMI thresholds for Asian populations 2-3 kg/m² lower than standard thresholds.""",
    },
    {
        "pmid": "ADA2024-020",
        "title": "Sick Day Management and Diabetic Ketoacidosis",
        "authors": "American Diabetes Association",
        "year": "2024",
        "journal": "Diabetes Care",
        "text": """During illness, glucose levels typically rise due to stress hormones and may require increased insulin.
Sick day rules for type 1 and insulin-dependent type 2: NEVER stop insulin, even if not eating.
Check blood glucose every 2-4 hours. Check urine or blood ketones if glucose >250 mg/dL.
Small doses of rapid-acting insulin (correction doses) may be needed every 3-4 hours.
Maintain hydration: clear fluids, broth, electrolyte drinks if not eating normally.
Seek emergency care: glucose >300 despite correction, moderate/large ketones, vomiting, inability to keep fluids down, confusion.
Diabetic ketoacidosis (DKA) triad: hyperglycemia (>250 mg/dL), ketonemia/ketonuria, metabolic acidosis (pH <7.3).
More common in type 1 but occurs in type 2. Precipitants: infection, insulin omission, new diagnosis, surgery.
DKA symptoms: polyuria, polydipsia, nausea/vomiting, abdominal pain, fruity breath, Kussmaul breathing, lethargy.
Treatment: IV fluid resuscitation, insulin infusion, potassium replacement, identify and treat precipitant.
Hyperosmolar hyperglycemic state (HHS): type 2 diabetes, glucose >600 mg/dL, no significant ketosis, profound dehydration.""",
    },
    {
        "pmid": "ADA2024-021",
        "title": "Foot Care and Diabetic Foot Ulcers",
        "authors": "American Diabetes Association",
        "year": "2024",
        "journal": "Diabetes Care",
        "text": """Diabetic foot complications are the leading cause of non-traumatic lower limb amputation globally.
Risk factors: peripheral neuropathy, peripheral artery disease, foot deformities, previous ulcer or amputation.
Annual comprehensive foot exam: inspect skin integrity, nail condition, check pulses, monofilament testing, vibration.
Daily foot inspection recommended for all patients; mirror for bottom of feet.
Warning signs requiring prompt medical attention: any break in skin, new callus, redness, warmth, swelling, dark spot under callus.
Ulcer classification (Wagner): Grade 0-superficial, 1-full thickness, 2-tendon/capsule, 3-osteomyelitis/abscess, 4-forefoot gangrene, 5-whole foot gangrene.
Treatment: offloading (total contact cast gold standard), debridement, wound care, infection management, revascularization if needed.
Infection signs: purulent discharge, surrounding cellulitis, fever, elevated WBC, probing to bone (osteomyelitis).
Charcot foot: acute destructive arthropathy from neuropathy — presents as hot, swollen, erythematous foot without ulcer.
Prevention: proper footwear (diabetic shoes), daily inspection, regular podiatry, glycemic control, smoking cessation.""",
    },
    {
        "pmid": "ADA2024-022",
        "title": "Diabetes in Older Adults",
        "authors": "American Diabetes Association",
        "year": "2024",
        "journal": "Diabetes Care",
        "text": """Diabetes affects 25-30% of adults aged 65 and older and presents unique management challenges.
Glycemic targets should be individualized: healthy older adults with long life expectancy: HbA1c <7.0-7.5%.
Complex/intermediate health: HbA1c <8.0%. Very complex/poor health: HbA1c <8.5%.
Hypoglycemia is particularly dangerous in older adults: increased fall risk, cognitive impairment, cardiac events.
Prefer medications with low hypoglycemia risk: DPP-4 inhibitors, GLP-1 agonists, SGLT2 inhibitors (if appropriate eGFR).
Avoid: glyburide (long-acting, high hypoglycemia risk); sliding scale insulin (unpredictable).
Cognitive decline and dementia more common; may impair self-management. Caregiver involvement essential.
Polypharmacy: medication reconciliation important; deprescribing may be appropriate.
Functional assessment: activities of daily living, fall risk, nutritional status, social support.
Frailty: consider less intensive targets; focus on quality of life and symptom management.
Vaccination: flu (annually), pneumococcal, shingles (Shingrix), COVID-19 — all recommended.""",
    },
    {
        "pmid": "ADA2024-023",
        "title": "Preventing Type 2 Diabetes",
        "authors": "American Diabetes Association",
        "year": "2024",
        "journal": "Diabetes Care",
        "text": """Type 2 diabetes can be prevented or significantly delayed in high-risk individuals.
Intensive lifestyle intervention (ILI): 7% weight loss + 150 min/week physical activity reduces diabetes risk by 58%.
Metformin reduces risk by 31% in prediabetes; particularly effective in BMI ≥35, history of gestational diabetes, age <60.
Other agents with evidence: thiazolidinediones, acarbose, orlistat, GLP-1 agonists, SGLT2 inhibitors.
Risk factors for type 2 diabetes: obesity (especially abdominal), family history, gestational diabetes, PCOS,
prediabetes, physical inactivity, age >45, certain ethnicities (South Asian, Hispanic, African American, Native American).
FINDRISC score predicts 10-year risk; ADA Risk Test available at diabetes.org.
Screening: every 3 years for adults >45; more frequently if risk factors present.
Diet: Mediterranean-style or low-carbohydrate diet most supported by evidence for prevention.
Sleep: poor sleep (both short and long duration) associated with insulin resistance and diabetes risk.
Stress management: chronic psychological stress activates HPA axis, worsening insulin resistance.""",
    },
    {
        "pmid": "ADA2024-024",
        "title": "Diabetes Remission",
        "authors": "American Diabetes Association",
        "year": "2024",
        "journal": "Diabetes Care",
        "text": """Remission of type 2 diabetes is defined as HbA1c <6.5% for at least 3 months without glucose-lowering medications.
Partial remission: HbA1c <6.5% or fasting glucose 100-125 mg/dL for at least 3 months off medications.
Complete remission: HbA1c <6% or normal fasting glucose for at least 3 months off medications.
Methods most likely to achieve remission: bariatric/metabolic surgery (50-80%), very low calorie diets (500-800 kcal/day),
intensive lifestyle intervention with significant weight loss (10-15%), GLP-1/GIP agonists (tirzepatide).
Factors predicting remission success: shorter diabetes duration (<6 years), lower HbA1c at baseline,
no insulin use, greater weight loss, younger age, higher C-peptide (preserved beta cell function).
Even after remission, ongoing monitoring required — relapse occurs in 50% within 5 years.
Annual HbA1c testing, cardiovascular risk management, and healthy lifestyle maintenance important in remission.
The DiRECT trial showed 86% remission with intensive low-calorie diet at 1 year, 36% at 5 years with ongoing support.""",
    },
]


def seed_database():
    print("Initializing DiabetesVectorStore...")
    store = DiabetesVectorStore()

    if store.count() > 0:
        print(f"Database already has {store.count()} chunks. Skipping seeding.")
        return

    print(f"Seeding {len(DIABETES_KNOWLEDGE)} knowledge articles into ChromaDB...")
    documents = []
    for article in DIABETES_KNOWLEDGE:
        text = article["text"].strip()
        words = text.split()
        chunk_size = 150
        overlap = 20
        chunks = []
        i = 0
        while i < len(words):
            chunk = " ".join(words[i:i + chunk_size])
            chunks.append(chunk)
            i += chunk_size - overlap

        for j, chunk in enumerate(chunks):
            documents.append({
                "id": f"{article['pmid']}_chunk_{j}",
                "text": chunk,
                "title": article["title"],
                "authors": article["authors"],
                "year": article["year"],
                "pmid": article["pmid"],
            })

    store.add_documents(documents)
    print(f"Successfully seeded {len(documents)} chunks from {len(DIABETES_KNOWLEDGE)} articles.")
    print(f"Total documents in ChromaDB: {store.count()}")


if __name__ == "__main__":
    seed_database()
