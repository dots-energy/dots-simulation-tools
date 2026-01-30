import requests
import json

class RestApiBase:

    def __init__(self, base_url):        
        if not base_url.endswith("/"):
            base_url += "/"
        self.base_url = base_url

    def process_query_params(self, params):
        query_param_string = ''
        sep = '?'
        for key, value in params.items():
            query_param_string += f'{sep}{key}={value}'
            sep = '&'
        return query_param_string

    def do_http_call(self, url, method, params={}, json_params=True, http_headers={}):
        try:
            params_value = params
            if json_params:
                params_value = json.dumps(params)
            if method =='POST':
                return self.process_response(requests.post(url, data=params_value, headers=http_headers, verify=False))
            elif method=='GET':
                return self.process_response(requests.get(url, headers=http_headers, verify=False))
            return None
        except Exception as e:
            print(f'Request exception occurred on url {url} method: {method} params: {params}')

    def process_response(self, response):
        if response.status_code in range(200,207):
            return json.loads(response.content)
        elif response.status_code == 404:
            print(f"api url not found {response.request.url}")
        else:
            print(f"api request failed HTTP statuscode: {response.status_code} Url: {response.request.url}")
        return None

    def get_request(self, url, query_params={}, http_headers={}):
        request_url = f'{self.base_url}{url}{self.process_query_params(query_params)}'
        return self.do_http_call(request_url, 'GET', http_headers=http_headers)

    def post_request(self, url, param_object, json_params=True, query_params={}, http_headers={}):
        request_url = f'{self.base_url}{url}{self.process_query_params(query_params)}'
        return self.do_http_call(request_url, 'POST', param_object, json_params, http_headers)
