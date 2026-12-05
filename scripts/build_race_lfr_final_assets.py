"""Clarify frozen plot labels without changing any tabulated scientific value."""
from pathlib import Path
import sys

ROOT=Path(__file__).resolve().parents[1]
sys.path.insert(0,str(ROOT))
from src.controlled_data import sha,json_write


def main():
    import matplotlib
    matplotlib.use('Agg')
    from matplotlib.figure import Figure
    from src import race_lfr_final_analysis as analysis
    from src import race_lfr_final_test as study
    assets=study.OUT/'report_assets'
    before={p.name:sha(p) for p in assets.glob('*.csv')}
    original=Figure.savefig
    labels={'raw':'Original features','global_threshold':'Global threshold','sex_EO':'Sex EO',
        'race_EO':'Race EO','sex_lfr_az10':'Sex LFR (w10)','race_lfr_az0':'Race LFR (w0)',
        'race_lfr_az1':'Race LFR fair (Employment w1)',
        'race_lfr_az10':'Race LFR fair (Income w10)'}
    def clarified(figure,*args,**kwargs):
        for ax in figure.axes:
            text=[tick.get_text() for tick in ax.get_xticklabels()]
            if 'Other race' in text:
                ax.set_xticks(ax.get_xticks(),[s.replace('Other race','Some Other Race') for s in text],rotation=18)
            legend=ax.get_legend()
            if legend and any(t.get_text()=='race_lfr_az10' for t in legend.get_texts()):
                for item in legend.get_texts():
                    old=item.get_text()
                    if old=='race_lfr_az10':
                        item.set_text('Race LFR fair (w1 / w10)')
                    elif old in labels:
                        item.set_text(labels[old])
        return original(figure,*args,**kwargs)
    Figure.savefig=clarified
    try:
        analysis.report(study.read(study.CONFIG))
    finally:
        Figure.savefig=original
    assert before=={p.name:sha(p) for p in assets.glob('*.csv')}
    provenance=study.read(assets/'provenance.json')
    provenance.update(formatting_driver_sha256=sha(Path(__file__)),numeric_tables_unchanged=True,
        presentation_changes=['Some Other Race is the original separate code8 group',
            'shared fair-race legend explicitly denotes Employment weight1 / Income weight10'])
    json_write(assets/'provenance.json',provenance)
    print('PASS clarified race labels/shared legend; all numeric report tables unchanged.')


if __name__=='__main__':
    main()
