import os
import asyncio
from dotenv import load_dotenv
import discord
from discord import app_commands
from discord.ui import View, Button

load_dotenv()
TOKEN = os.getenv("BOT_TOKEN")
GUILD_ID = int(os.getenv("GUILD_ID"))

# 追加：Renderに置いたFlaskのログインURL
JOIN_BASE_URL = os.getenv("JOIN_BASE_URL", "").rstrip("/")

intents = discord.Intents.default()
client = discord.Client(intents=intents)
tree = app_commands.CommandTree(client)

@client.event
async def on_ready():
    await tree.sync(guild=discord.Object(id=GUILD_ID))
    print(f"✅ Logged in as {client.user}")

# ======================
# /call コマンド（本人用リンクを返す）
# ======================
@tree.command(name="call", description="あなたの認可リンクを表示します", guild=discord.Object(id=GUILD_ID))
async def call_command(interaction: discord.Interaction):
    if not JOIN_BASE_URL:
        await interaction.response.send_message("❌ JOIN_BASE_URL が未設定です（運営に連絡してください）", ephemeral=True)
        return

    # 認可ページ（固定でOK。ユーザーIDはOAuth側で取得）
    login_url = f"{JOIN_BASE_URL}"

    view = View()
    view.add_item(Button(label="認証して参加する", url=login_url, style=discord.ButtonStyle.link))

    # 実行者だけに見えるように返す（チャンネル汚さない）
    await interaction.response.send_message(
        "🔐 下のボタンからDiscordでログインすると、自動でサーバーに参加できます。",
        view=view,
        ephemeral=True
    )

# ======================
# /verify コマンド（チャンネルにボタンつきEmbedを設置）
# ======================
@tree.command(name="verify", description="認証ボタンを設置します", guild=discord.Object(id=GUILD_ID))
@app_commands.describe(
    title="Embedのタイトル",
    description="Embedの説明文",
    image_url="画像URL（任意）",
    button_label="ボタンに表示するテキスト（例: 認証する）",
    color="Embedの色（例: #00b894）"
)
async def verify_command(
    interaction: discord.Interaction,
    title: str,
    description: str,
    image_url: str = None,
    button_label: str = "認証して参加する",
    color: str = "#00b894"
):
    # 管理者チェック
    if not interaction.user.guild_permissions.administrator:
        await interaction.response.send_message("❌ このコマンドは管理者のみ使用できます。", ephemeral=True)
        return

    if not JOIN_BASE_URL:
        await interaction.response.send_message("❌ JOIN_BASE_URL が未設定です（運営に連絡してください）", ephemeral=True)
        return

    # カラーコード
    try:
        color_int = int(color.replace("#", ""), 16)
    except Exception:
        color_int = 0x00b894

    embed = discord.Embed(title=title, description=description, color=color_int)
    if image_url:
        embed.set_image(url=image_url)

    view = View()
    view.add_item(Button(label=button_label, url=JOIN_BASE_URL, style=discord.ButtonStyle.link))

    await interaction.response.send_message("✅ 認証メッセージを設置しました！", ephemeral=True)
    await interaction.channel.send(embed=embed, view=view)

# ======================
# メイン
# ======================
if __name__ == "__main__":
    try:
        asyncio.set_event_loop_policy(asyncio.WindowsSelectorEventLoopPolicy())  # Windows対策
    except Exception:
        pass
    client.run(TOKEN)
