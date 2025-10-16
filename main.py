import os
import asyncio
from dotenv import load_dotenv
import discord
from discord import app_commands
from discord.ui import View, Button

load_dotenv()
TOKEN = os.getenv("BOT_TOKEN")
GUILD_ID = int(os.getenv("GUILD_ID"))

intents = discord.Intents.default()
client = discord.Client(intents=intents)
tree = app_commands.CommandTree(client)


@client.event
async def on_ready():
    await tree.sync(guild=discord.Object(id=GUILD_ID))
    print(f"✅ Logged in as {client.user}")


# ======================
# /call コマンド（既存）
# ======================
@tree.command(name="call", description="ユーザーを自動追加します", guild=discord.Object(id=GUILD_ID))
async def call_command(interaction: discord.Interaction):
    user = interaction.user
    await interaction.response.send_message(f"✅ {user.name} さんを追加処理中...", ephemeral=True)
    await interaction.followup.send(f"🎉 {user.mention} をサーバーに追加完了！", ephemeral=False)


# ======================
# /verify コマンド（新規）
# ======================
@tree.command(name="verify", description="認証ボタンを設置します", guild=discord.Object(id=GUILD_ID))
@app_commands.describe(
    title="Embedのタイトル",
    description="Embedの説明文",
    image_url="画像URL（任意）",
    link_url="ボタンを押したときに飛ばすURL",
    button_label="ボタンに表示するテキスト（例: 認証する）",
    color="Embedの色（例: #00b894）"
)
async def verify_command(
    interaction: discord.Interaction,
    title: str,
    description: str,
    link_url: str,
    image_url: str = None,
    button_label: str = "認証する",
    color: str = "#00b894"
):
    # 管理者チェック
    if not interaction.user.guild_permissions.administrator:
        await interaction.response.send_message("❌ このコマンドは管理者のみ使用できます。", ephemeral=True)
        return

    # カラーコードを変換
    try:
        color_int = int(color.replace("#", ""), 16)
    except:
        color_int = 0x00b894

    embed = discord.Embed(title=title, description=description, color=color_int)
    if image_url:
        embed.set_image(url=image_url)

    # URLボタン作成
    button = Button(label=button_label, url=link_url, style=discord.ButtonStyle.link)
    view = View()
    view.add_item(button)

    await interaction.response.send_message("✅ 認証メッセージを送信しました！", ephemeral=True)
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
