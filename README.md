# Google ADK 開発環境セットアップ

## 1. Python のインストール

pyenv で Python 3.13.13 を管理します。  
`.python-version` ファイルがあるので、**pyenv さえ入れておけばこのディレクトリでは自動的に 3.13.13 が使われます。**

```bash
# pyenv をインストール（macOS）
brew install pyenv
```

`~/.zshrc` に以下を追記して `source ~/.zshrc` で反映：

```bash
export PYENV_ROOT="$HOME/.pyenv"
export PATH="$PYENV_ROOT/bin:$PATH"
eval "$(pyenv init -)"
```

```bash
# Python 3.13.13 をインストール
pyenv install 3.13.13
```

---

## 2. 仮想環境のセットアップ

仮想環境はパッケージをプロジェクト内に閉じ込めるための仕組みです。

```bash
# 作成（初回のみ）
python -m venv .venv

# 有効化（ターミナルを開くたびに実行）
source .venv/bin/activate        # Mac / Linux
.venv\Scripts\Activate.ps1      # Windows（PowerShell）
```

有効化できるとプロンプトの先頭に `(.venv)` と表示されます。

---

## 3. ADK のインストール

仮想環境を有効化した状態で実行してください。

```bash
pip install google-adk
```

```bash
# 確認
adk --version  # 1.0.0 以上が表示されれば OK
```

> `adk --version` が失敗する場合は、プロンプトに `(.venv)` が出ているか確認してください。
