import csv
import os
from datetime import datetime

DATA_FILE = os.path.join(os.path.dirname(__file__), '..', 'data', 'leads.csv')
OUTPUT_DIR = os.path.join(os.path.dirname(__file__), '..', 'outputs')


def load_leads(path):
    leads = []
    with open(path, newline='', encoding='utf-8') as f:
        reader = csv.DictReader(f)
        for row in reader:
            # convert numeric fields
            row['company_size'] = int(row['company_size'])
            row['annual_revenue'] = float(row['annual_revenue'])
            row['website_visits'] = int(row['website_visits'])
            row['email_opens'] = int(row['email_opens'])
            row['demo_requested'] = int(row['demo_requested'])
            row['budget_confirmed'] = int(row['budget_confirmed'])
            row['decision_maker'] = int(row['decision_maker'])
            row['response_time_hours'] = int(row['response_time_hours'])
            row['prior_purchase'] = int(row['prior_purchase'])
            row['inbound'] = int(row['inbound'])
            leads.append(row)
    return leads


def score_lead(lead):
    score = 0
    reasons = []

    # --- COMPANY SIZE (max 15 points) ---
    size = lead['company_size']
    if size >= 1000:
        score += 15
        reasons.append('+15 enterprise company (1000+ employees)')
    elif size >= 500:
        score += 12
        reasons.append('+12 large company (500+ employees)')
    elif size >= 100:
        score += 8
        reasons.append('+8 mid-size company (100+ employees)')
    elif size >= 50:
        score += 5
        reasons.append('+5 small-mid company (50+ employees)')
    else:
        score += 2
        reasons.append('+2 small company (<50 employees)')

    # --- ANNUAL REVENUE (max 15 points) ---
    rev = lead['annual_revenue']
    if rev >= 50000000:
        score += 15
        reasons.append('+15 revenue $50M+')
    elif rev >= 10000000:
        score += 12
        reasons.append('+12 revenue $10M+')
    elif rev >= 3000000:
        score += 8
        reasons.append('+8 revenue $3M+')
    elif rev >= 1000000:
        score += 5
        reasons.append('+5 revenue $1M+')
    else:
        score += 2
        reasons.append('+2 revenue under $1M')

    # --- WEBSITE ENGAGEMENT (max 15 points) ---
    visits = lead['website_visits']
    if visits >= 20:
        score += 15
        reasons.append('+15 very high website activity (20+ visits)')
    elif visits >= 10:
        score += 10
        reasons.append('+10 good website activity (10+ visits)')
    elif visits >= 5:
        score += 6
        reasons.append('+6 moderate website activity')
    elif visits >= 2:
        score += 3
        reasons.append('+3 low website activity')
    else:
        score += 0
        reasons.append('+0 almost no website activity')

    # --- EMAIL ENGAGEMENT (max 10 points) ---
    opens = lead['email_opens']
    if opens >= 15:
        score += 10
        reasons.append('+10 opening all emails (very engaged)')
    elif opens >= 8:
        score += 7
        reasons.append('+7 opening most emails')
    elif opens >= 4:
        score += 4
        reasons.append('+4 opening some emails')
    else:
        score += 1
        reasons.append('+1 low email engagement')

    # --- BUYING SIGNALS (max 25 points) ---
    if lead['demo_requested']:
        score += 10
        reasons.append('+10 requested a demo (strong buying signal)')

    if lead['budget_confirmed']:
        score += 10
        reasons.append('+10 budget confirmed')

    if lead['decision_maker']:
        score += 5
        reasons.append('+5 talking to decision maker')

    # --- RESPONSE TIME (max 10 points) ---
    # faster response = more interested
    rt = lead['response_time_hours']
    if rt <= 2:
        score += 10
        reasons.append('+10 responded within 2 hours (very hot)')
    elif rt <= 8:
        score += 7
        reasons.append('+7 responded same day')
    elif rt <= 24:
        score += 4
        reasons.append('+4 responded within 24 hours')
    elif rt <= 48:
        score += 2
        reasons.append('+2 responded within 48 hours')
    else:
        score += 0
        reasons.append('+0 slow to respond (cold lead)')

    # --- BONUS POINTS (max 10 points) ---
    if lead['prior_purchase']:
        score += 6
        reasons.append('+6 existing customer (repeat business)')

    if lead['inbound']:
        score += 4
        reasons.append('+4 inbound lead (they came to us)')

    return min(score, 100), reasons  # cap at 100


def priority_label(score):
    if score >= 80:
        return 'HOT'
    elif score >= 60:
        return 'WARM'
    elif score >= 40:
        return 'COOL'
    else:
        return 'COLD'


def call_action(score, lead):
    if score >= 80:
        return 'Call TODAY — assign to senior sales rep immediately'
    elif score >= 60:
        return 'Follow up within 24h — schedule demo this week'
    elif score >= 40:
        return 'Nurture with email sequence — check back in 2 weeks'
    else:
        return 'Low priority — add to newsletter, revisit in 30 days'


def section(title):
    print('\n' + '=' * 58)
    print('  ' + title)
    print('=' * 58)


def save_report(scored_leads, filepath):
    os.makedirs(os.path.dirname(filepath), exist_ok=True)

    with open(filepath, 'w', encoding='utf-8') as f:
        f.write('LEAD SCORING REPORT\n')
        f.write(f'Generated: {datetime.now().strftime("%Y-%m-%d %H:%M")}\n')
        f.write(f'Total leads scored: {len(scored_leads)}\n\n')

        hot = [l for l in scored_leads if l['_priority'] == 'HOT']
        warm = [l for l in scored_leads if l['_priority'] == 'WARM']
        cool = [l for l in scored_leads if l['_priority'] == 'COOL']
        cold = [l for l in scored_leads if l['_priority'] == 'COLD']

        f.write(f'HOT leads:  {len(hot)}\n')
        f.write(f'WARM leads: {len(warm)}\n')
        f.write(f'COOL leads: {len(cool)}\n')
        f.write(f'COLD leads: {len(cold)}\n\n')

        f.write('=' * 58 + '\n')
        f.write('RANKED LEADS (best to worst)\n')
        f.write('=' * 58 + '\n\n')

        for i, lead in enumerate(scored_leads, 1):
            f.write(f'{i}. [{lead["_priority"]:<4}] {lead["company"]} — Score: {lead["_score"]}/100\n')
            f.write(f'   Contact: {lead["contact"]} | {lead["industry"]} | {lead["country"]}\n')
            f.write(f'   Action: {call_action(lead["_score"], lead)}\n')
            f.write(f'   Why this score:\n')
            for reason in lead['_reasons']:
                f.write(f'     {reason}\n')
            f.write('\n')


def main():
    print('Loading leads...')
    leads = load_leads(DATA_FILE)
    print(f'{len(leads)} leads loaded.\n')

    # score all leads
    for lead in leads:
        score, reasons = score_lead(lead)
        lead['_score'] = score
        lead['_reasons'] = reasons
        lead['_priority'] = priority_label(score)

    # sort by score
    leads.sort(key=lambda x: x['_score'], reverse=True)

    section('LEAD PRIORITY BREAKDOWN')
    hot = [l for l in leads if l['_priority'] == 'HOT']
    warm = [l for l in leads if l['_priority'] == 'WARM']
    cool = [l for l in leads if l['_priority'] == 'COOL']
    cold = [l for l in leads if l['_priority'] == 'COLD']
    print(f'  🔴 HOT  (80-100): {len(hot)} leads — call today')
    print(f'  🟠 WARM (60-79):  {len(warm)} leads — follow up this week')
    print(f'  🟡 COOL (40-59):  {len(cool)} leads — nurture')
    print(f'  🔵 COLD (0-39):   {len(cold)} leads — low priority')

    section('ALL LEADS RANKED')
    print(f'  {"#":<3} {"Priority":<6} {"Score":>5} {"Company":<20} {"Industry":<16} {"Country"}')
    print('  ' + '-' * 70)
    for i, lead in enumerate(leads, 1):
        p = lead['_priority']
        print(f'  {i:<3} {p:<6} {lead["_score"]:>5}/100  {lead["company"]:<20} {lead["industry"]:<16} {lead["country"]}')

    section('TOP 5 — CALL THESE TODAY')
    for lead in leads[:5]:
        print(f'\n  {lead["company"]} ({lead["contact"]})')
        print(f'  Score: {lead["_score"]}/100 | {lead["industry"]} | {lead["country"]}')
        print(f'  Action: {call_action(lead["_score"], lead)}')
        print(f'  Key signals: {lead["_reasons"][0]}, {lead["_reasons"][1]}')

    section('DO NOT WASTE TIME ON THESE')
    for lead in leads[-3:]:
        print(f'  {lead["company"]} — Score: {lead["_score"]}/100 — {call_action(lead["_score"], lead)}')

    out = os.path.join(OUTPUT_DIR, 'lead_scores.txt')
    save_report(leads, out)
    print(f'\nFull report saved -> {out}\n')


if __name__ == '__main__':
    main()
