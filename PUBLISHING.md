# PyPI release checklist

The package distribution name is `patchlens-cv`; the import name is `patchlens`.
The short PyPI name `patchlens` belongs to a different project.

## 1. Check the project name

Before uploading, open `https://pypi.org/project/patchlens-cv/` while signed in to PyPI.
If the project page already exists and is not yours, stop and choose another distribution name in
`pyproject.toml`. PyPI project names are first-come, first-served.

## 2. Build and validate locally (Windows PowerShell)

From the extracted project folder:

```powershell
py -m venv .venv
.\.venv\Scripts\Activate.ps1
python -m pip install --upgrade pip
python -m pip install -e ".[dev]"
python -m pytest
python -m coverage run -m pytest
python -m coverage report
python -m ruff check .
python -m mypy
python -m build
python -m twine check dist/*
```

Expected build outputs:

- `dist/patchlens_cv-1.0.0-py3-none-any.whl`
- `dist/patchlens_cv-1.0.0.tar.gz`

Do not edit a release after building it. If source changes, rebuild and increment the version in
both `pyproject.toml` and `src/patchlens/__init__.py`.

## 3. Create accounts and tokens

1. Create/verify your account at `https://pypi.org/account/register/`.
2. Create a separate account at `https://test.pypi.org/account/register/`.
3. Enable two-factor authentication on both accounts.
4. Create a project-scoped API token on TestPyPI and, after testing, a project-scoped API token on PyPI.
5. Never paste tokens into source files, README files, Git commits, screenshots, or chat messages.

## 4. Upload to TestPyPI first

```powershell
python -m twine upload --repository testpypi dist/*
```

When prompted, enter username `__token__` and paste the TestPyPI token as the password.

Verify the uploaded package in the TestPyPI project page, then test installation in a clean environment:

```powershell
py -m venv .venv-test
.\.venv-test\Scripts\Activate.ps1
python -m pip install --index-url https://test.pypi.org/simple/ --extra-index-url https://pypi.org/simple/ patchlens-cv==1.0.0
python -c "from PIL import Image; from patchlens import extract_patches; print(len(extract_patches(Image.new('RGB', (32, 32)), 16)))"
```

The expected output is `4`.

## 5. Publish to the real PyPI

After the TestPyPI install succeeds, deactivate the test environment and run:

```powershell
python -m twine upload dist/*
```

Enter username `__token__` and your PyPI project-scoped token when prompted. Then verify:

- `https://pypi.org/project/patchlens-cv/`
- `python -m pip install patchlens-cv`

## 6. Optional: GitHub Actions Trusted Publishing

This repository includes `.github/workflows/publish.yml`. After you create a GitHub repository and push this source tree:

1. On PyPI, open **Publishing** and add a Trusted Publisher for GitHub Actions.
2. Enter your actual GitHub owner, repository name, workflow filename `publish.yml`, and environment name `pypi`.
3. Create the GitHub environment named `pypi` if it does not exist.
4. Create and publish a GitHub Release with tag `v1.0.0`.
5. Confirm the workflow completed and verify the release on PyPI.

The workflow uses PyPI Trusted Publishing; it does not require a long-lived PyPI API token in GitHub secrets. Do not enable this workflow until the repository and publisher settings are correct.

## Release safety

- Do not upload the demo distribution `patchlens-ramamoorthy-demo` as this production package.
- Do not upload twice using the same version. PyPI does not allow replacing an existing release file.
- Keep `pyproject.toml` and `src/patchlens/__init__.py` versions synchronized.
- Run the full tests and `twine check` on the exact files you intend to upload.
