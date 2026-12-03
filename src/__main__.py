"""One entry point for presentation and experiment commands."""

import argparse
import runpy
import sys
import os
from pathlib import Path

COMMANDS = {
    'train-reviewed': ('src.models.run_reviewed', 'Reproduce the reviewed 11k experiment with the preserved human holdout'),
    'review-expansion': ('src.annotate.review_expansion', 'Record user-confirmed human review of the model-assisted extension'),
    'expand': ('src.annotate.expand', 'Automatically label new comments using the manually trained model'),
    'import-manual': ('src.annotate.import_manual', 'Import the completed manual queue and freeze human_v2'),
    'annotate': ('src.annotate.xlmr_silver', 'Generate automatic labels for the 1,000-comment project sample'),
    'finalize-annotations': ('src.annotate.finalize', 'Merge the manual reference with automatic project labels'),
    'notebooks': (None, 'Execute all presentation notebooks with this Python environment'),
    'compare': ('src.eval.presentation', 'Recompute presentation tables, chart and paired tests'),
    'errors': ('src.eval.error_analysis', 'Rebuild the detailed error report (local audit inputs required)'),
    'review': ('src.eval.human_review', 'Rebuild the historical original 100-comment audit'),
    'demo': ('src.models.demo_sentiment', 'Predict sentiment for a quoted comment'),
    'train': ('src.models.run_review_holdout', 'Train and evaluate on the human holdout'),
    'cv': ('src.models.run_cv', 'Run cross-validation on explicitly supplied frozen splits'),
}


def main():
    parser = argparse.ArgumentParser(description=__doc__)
    parser.add_argument('command', choices=COMMANDS, help='; '.join(f'{k}: {v[1]}' for k, v in COMMANDS.items()))
    args, remaining = parser.parse_known_args()
    if args.command == 'notebooks':
        if remaining:
            parser.error('notebooks takes no additional arguments')
        import nbformat
        from nbclient import NotebookClient
        from jupyter_client import KernelManager
        root = Path(__file__).resolve().parents[1]
        for path in sorted((root / 'notebooks').glob('[0-9]*.ipynb')):
            print(f'Executing {path.name}', flush=True)
            notebook = nbformat.read(path, as_version=4)
            manager = KernelManager(kernel_name='python3')
            # Use the current venv even when another system kernel is registered.
            manager.kernel_spec.argv = [sys.executable, '-m', 'ipykernel_launcher', '-f', '{connection_file}']
            client = NotebookClient(notebook, km=manager, timeout=1800,
                                    resources={'metadata': {'path': str(root)}})
            try:
                client.execute(env={**os.environ, 'IPYTHONDIR': str(root / '.tmp/ipython'),
                                    'JUPYTER_RUNTIME_DIR': str(root / '.tmp/jupyter-runtime')})
                nbformat.validate(notebook)
                nbformat.write(notebook, path)
            finally:
                if manager.has_kernel:
                    manager.shutdown_kernel(now=True)
            print(f'Saved {path.name}', flush=True)
        return
    sys.argv = [COMMANDS[args.command][0], *remaining]
    runpy.run_module(COMMANDS[args.command][0], run_name='__main__')


if __name__ == '__main__':
    main()
