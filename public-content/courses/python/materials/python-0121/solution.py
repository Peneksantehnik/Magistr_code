def theme(explicit,config):
    if explicit is not None:return explicit
    return config.get('theme','system')
assert theme('',{'theme':'dark'})==''
assert theme(None,{'theme':'dark'})=='dark'
assert theme(None,{})=='system'
print('3 сценария прошли')
