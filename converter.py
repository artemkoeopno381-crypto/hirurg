# meta developer: @aaaiaooaaooa
# scope: hikka_only

import json
from urllib.request import urlopen
from .. import loader, utils


@loader.tds
class CurrencyConverterMod(loader.Module):
    """Модуль для конвертации любой валюты (TMT, RUB, USD, EUR, BTC, TON и др.)"""

    strings = {"name": "UniversalConverter"}

    async def cvcmd(self, message):
        """<сумма> <из чего> <во что> - Сконвертировать валюту
        Примеры:
        .cv 100 tmt rub
        .cv 500 rub usd
        .cv 1 btc usdt
        .cv 10 eur tmt"""

        args = utils.get_args(message)

        if len(args) < 3:
            await utils.answer(
                message,
                "⚠️ <b>Использование:</b> <code>.cv <сумма> <из чего> <во что></code>\n\n"
                "<i>Примеры:</i>\n"
                "• <code>.cv 100 tmt rub</code> (Манаты в Рубли)\n"
                "• <code>.cv 50 usd tmt</code> (Доллары в Манаты)\n"
                "• <code>.cv 200 eur rub</code> (Евро в Рубли)",
            )
            return

        try:
            amount = float(args[0].replace(",", "."))
        except ValueError:
            await utils.answer(
                message, "❌ <b>Ошибка:</b> Сумма должна быть числом!"
            )
            return

        from_curr = args[1].upper()
        to_curr = args[2].upper()

        # Корректировка для популярных обозначений
        if from_curr == "TMN":
            from_curr = "TMT"
        if to_curr == "TMN":
            to_curr = "TMT"

        await utils.answer(message, "⏳ <b>Получаю курс валют...</b>")

        try:
            # Бесплатный API без ключей с поддержкой TMT (туркменского маната)
            url = f"https://open.er-api.com/v6/latest/{from_curr}"

            # Делаем запрос через стандартную библиотеку (без лишних pip-пакетов)
            response = urlopen(url, timeout=5)
            data = json.loads(response.read().decode("utf-8"))

            if data.get("result") == "error":
                await utils.answer(
                    message,
                    f"❌ <b>Ошибка:</b> Валюта <code>{from_curr}</code> не найдена.",
                )
                return

            rates = data.get("rates", {})

            if to_curr not in rates:
                await utils.answer(
                    message,
                    f"❌ <b>Ошибка:</b> Валюта <code>{to_curr}</code> не найдена.",
                )
                return

            rate = rates[to_curr]
            result = amount * rate

            # Красивое форматирование чисел
            res_str = (
                f"{result:.2f}" if result >= 0.01 else f"{result:.6f}"
            )

            text = (
                f"💱 <b>Конвертация валют:</b>\n\n"
                f"💵 <b>Исходная сумма:</b> <code>{amount:g} {from_curr}</code>\n"
                f"💰 <b>Результат:</b> <code>{res_str} {to_curr}</code>\n\n"
                f"📊 <b>Курс:</b> <code>1 {from_curr} = {rate:.4f} {to_curr}</code>"
            )

            await utils.answer(message, text)

        except Exception as e:
            await utils.answer(
                message,
                f"❌ <b>Не удалось получить курс.</b>\nПроверьте правильность кодов валют.\n<i>Ошибка: {e}</i>",
          )
