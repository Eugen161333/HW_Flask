import uuid
from datetime import datetime

from flask import Flask, jsonify, request

app = Flask(__name__)
app.json.ensure_ascii = False


# Хранилище объявлений: словарь {id: объявление}
ADS = {}


def validate(data):
    """Проверяем, что в запросе есть заголовок, описание и владелец."""
    if not data:
        return "Пустой запрос: нужен JSON"
    missing = [field for field in ("title", "description", "owner") if not data.get(field)]
    if missing:
        return f"Отсутствуют поля: {', '.join(missing)}"
    return None


@app.route("/ads", methods=["GET"])
def get_ads():
    """Список всех объявлений."""
    return jsonify(list(ADS.values())), 200


@app.route("/ads", methods=["POST"])
def create_ad():
    """Создание объявления."""
    data = request.get_json(silent=True)
    error = validate(data)
    if error:
        return jsonify({"error": error}), 400

    ad_id = str(uuid.uuid4())
    ad = {
        "id": ad_id,
        "title": data["title"],
        "description": data["description"],
        "owner": data["owner"],
        "creation_date": datetime.now().strftime("%d.%m.%Y %H:%M:%S"),
    }
    ADS[ad_id] = ad
    return jsonify(ad), 201


@app.route("/ads/<ad_id>", methods=["GET"])
def get_ad(ad_id):
    """Получение одного объявления."""
    ad = ADS.get(ad_id)
    if not ad:
        return jsonify({"error": "Объявление не найдено"}), 404
    return jsonify(ad), 200


@app.route("/ads/<ad_id>", methods=["PUT"])
def update_ad(ad_id):
    """Редактирование объявления."""
    ad = ADS.get(ad_id)
    if not ad:
        return jsonify({"error": "Объявление не найдено"}), 404

    data = request.get_json(silent=True)
    if not data:
        return jsonify({"error": "Пустой запрос: нужен JSON"}), 400

    for field in ("title", "description", "owner"):
        if field in data and data[field]:
            ad[field] = data[field]
    return jsonify(ad), 200


@app.route("/ads/<ad_id>", methods=["DELETE"])
def delete_ad(ad_id):
    """Удаление объявления."""
    if ad_id not in ADS:
        return jsonify({"error": "Объявление не найдено"}), 404
    del ADS[ad_id]
    return jsonify({"message": "Объявление удалено"}), 200


if __name__ == "__main__":
    app.run(debug=True)
