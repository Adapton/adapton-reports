"""Keep the numerator and denominator visible wherever the comparison changes."""
import re

def fraction(title, top, bottom, reading):
    return f'''<div class="metric"><b>{title}</b>
<span class="fraction" role="img" aria-label="{top} divided by {bottom}"><span>{top}</span><span>{bottom}</span></span>
<span>{reading}</span></div>'''

fresh = fraction('Speedup over Fresh', 'Fresh recomputation time', 'Policy repair time',
                 'Above 1× means repair beats a full recomputation. Both times exclude startup.')
direct = fraction('Gain over Demanded', 'Demanded repair time', 'Policy repair time',
                  'Above 1× means the policy beats an already incremental graph. Demanded itself is always 1×.')
both = '<div class="metrics">'+fresh+direct+'</div>'
region = fraction('Gain from buffering', 'Region repair time', 'API repair time',
                  'Above 1× favors publishing once per touched block. Below 1× favors publishing every write.')
worker = '<div class="metrics">'+fraction('PSAC++ speedup','C++ Fresh time','PSAC++ repair time','Compare each dashed curve with the C++ scan.')+fraction('Adapton speedup','Rust Fresh time','Rust policy repair time','Compare each solid curve with the Rust scan.')+'</div>'

publisher = '<div class="metrics">'+region+fraction('Compared with hand buffering',
    'Hand-buffered repair time', 'API repair time', 'Above 1× favors the API. Below 1× favors the hand-written loop.')+'</div>'
session = fraction('Short session including startup', 'Hand-buffered total time', 'API total time',
                   'Both totals include startup and 16 batches. Below 1× favors hand buffering.')

total = fraction('Session gain from buffering', 'Region cumulative time', 'API cumulative time',
                 'Both include startup. Above 1× favors the API. Below 1× favors publishing every write.')

def annotate(html):
    def figure(match):
        tag, key = match.group(0), match.group(1)
        if key in ('bst-width','ranges-time','worker-batches','inline-batches','touch-rs','touch-ml'):
            metric='<div class="units">Elapsed time · Lower is faster</div>'
        elif key.endswith('crossover') or key in ('prime-rs','first-use'):
            metric='<div class="units">Cross-over · Cumulative time including startup · Lower is faster</div>'
        elif key=='rake-speedup':
            metric='<div class="metrics">'+fraction('PSAC++ speedup','Rust contraction rebuild time','PSAC++ step time','Above 1× beats rebuilding the contraction.')+fraction('Demanded speedup','Rust contraction rebuild time','Demanded step time','All times include the swap and queries.')+'</div>'
        elif key=='rake-walk-speedup':
            metric='<div class="metrics">'+fraction('PSAC++ speedup','C++ walk time','PSAC++ step time','Above 1× beats walking in C++.')+fraction('Demanded speedup','Rust walk time','Demanded step time','Above 1× beats walking in Rust.')+'</div>'
        elif key=='roots-speedup':
            metric='<div class="metrics">'+fraction('PSAC++ speedup','C++ Fresh walk time','PSAC++ step time','Both include the swap and queries.')+fraction('Demanded speedup','Rust Fresh walk time','Demanded step time','Above 1× beats walking the parent links.')+'</div>'
        elif key=='roots-control-speedup':
            metric=fraction('Speedup over rebuilding','Full comb rebuild and queries','Repair and queries','Above 1× favors the repair policy. Both use 64 layers per block.')
        elif key in ('ranges-speedup','bst-speedup'):
            metric='<div class="metrics">'+fraction('C++ speedup','C++ Fresh step time','C++ policy step time','Dashed curves include the edit and its queries.')+fraction('Rust speedup','Rust Fresh step time','Rust policy step time','Solid curves include the edit and its queries.')+'</div>'
        elif key=='splice-speedup':
            metric='<div class="metrics">'+fraction('C++ speedup','C++ Fresh time','PSAC++ or C++ walk time','Dashed curves use the C++ scan.')+fraction('Rust speedup','Rust Fresh time','Demanded or Rust walk time','Solid curves use the Rust scan.')+'</div>'
        elif key in ('worker-speedup','inline-speedup'):
            metric=worker
        elif key.endswith("-session-gain"):
            metric=total
        elif key.endswith("-selective-gain"):
            metric=direct
        elif key.startswith('demand-') or key.startswith('performance-'):
            metric=fresh if '-fresh-' in key else direct
        elif key.endswith(('speedup','batches')):
            metric=fresh
        else:
            return tag
        return tag+metric
    html=re.sub(r'<figure id="([a-z-]+)">',figure,html)
    return (html.replace('BOTH_METRICS',both).replace('FRESH_METRIC',fresh)
            .replace('PUBLISHER_METRICS',publisher).replace('SESSION_METRIC',session)
            .replace('TOTAL_METRIC',total).replace('REGION_METRIC',region).replace('WORKER_METRIC',worker))
