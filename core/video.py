import requests
from django.conf import settings


def create_room():
    """Создаёт видеовстречу в Яндекс Телемосте и возвращает ссылку для входа.
    Если что-то пошло не так, пишет причину в терминал и возвращает пустую строку."""
    try:
        response = requests.post(
            'https://cloud-api.yandex.net/v1/telemost-api/conferences',
            headers={
                'Authorization': f'OAuth {settings.TELEMOST_TOKEN}',
                'Content-Type': 'application/json',
            },
            json={'waiting_room_level': 'PUBLIC'},
            timeout=10,
        )
        response.raise_for_status()
        return response.json()['join_url']
    except Exception as error:
        
        print('Телемост не создал ссылку:', error)
        return ''