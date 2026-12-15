def route(path):
    routes = {'/': '200 Главная', '/help': '200 Помощь'}
    return routes.get(path.split('?')[0], '404')
print(route(input()))
