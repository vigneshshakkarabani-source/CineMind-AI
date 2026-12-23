"""Explicit scoring only. Default verifies the latest complete stage."""
import argparse
import subprocess
import sys
from src.evaluation import final_training as ft, final_evaluation as fe


def main():
    parser = argparse.ArgumentParser(description=__doc__)
    group = parser.add_mutually_exclusive_group()
    for flag in ('audit','freeze-config','train-final','evaluate-final','generate-reports','verify','package'):
        group.add_argument('--'+flag,action='store_true')
    args = parser.parse_args()
    if args.audit:
        ft.audit()
    elif args.freeze_config:
        ft.freeze()
    elif args.train_final:
        ft.train()
    elif args.evaluate_final:
        fe.evaluate()
    elif args.generate_reports:
        from src.evaluation.final_reports import generate
        generate(*fe.saved())
    elif args.package or args.verify:
        from release import package,verify
        package() if args.package else verify()
    else:
        ft.audit()
        if ft.CONFIG.exists():
            ft.check()
        if (ft.STORE/'model_manifest.json').exists():
            ft.load_final()
        if fe.MANIFEST.exists():
            print(fe.saved()[0])
        print('Checked available stages. No scoring requested.')


if __name__=='__main__':
    main()

