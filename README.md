# pylivoltek
Python API Client for the Livoltek API

## Requirements

Python 3.9+

## Installation & Usage
### pip install

You can install directly from Github

```sh
pip install git+https://github.com/adamlonsdale/pylivoltek.git
```
(you may need to run `pip` with root permission: `sudo pip install git+https://github.com/adamlonsdale/pylivoltek.git`)

Then import the package:
```python
import pylivoltek 
```

### Local install

Install from the repository root with `pip`:

```sh
python -m pip install .
```

For local development with `uv`:

```sh
uv sync
```

Then import the package:
```python
import pylivoltek
```

## Local BLE Modbus Mode

Local mode is available as an optional async API for Livoltek Hyper inverters that expose Modbus RTU over BLE. Install the BLE dependencies with:

```sh
python -m pip install "pylivoltek[local]"
```

Home Assistant should own Bluetooth discovery/proxy selection and pass a connectable Bleak device or client factory into the transport:

```python
from pylivoltek.local import LivoltekBleTransport, LivoltekLocalClient

transport = LivoltekBleTransport(ble_device=ble_device)
client = LivoltekLocalClient(transport)

live_data = await client.read_live_data()
schedule = await client.read_schedule()
await client.set_schedule_slot(3, "discharge", "00:45", "00:50", ["tue"])
```

The local client currently implements confirmed Hyper BLE behavior only: live register reads, work mode read, schedule read, schedule slot writes, and verified schedule slot disable. Work-mode writes, raw register writes, Gen2 EMS commands, and WiFi module changes are intentionally not exposed.

## Getting Started

Please follow the [installation procedure](#installation--usage) and then run the following:

```python
from __future__ import print_function
import time
import pylivoltek
from pylivoltek.rest import ApiException
from pprint import pprint


# create an instance of the API class
api_instance = pylivoltek.DefaultApi(pylivoltek.ApiClient(configuration))
user_token = NULL # object | User token
site_id = NULL # object | Site ID
serial_number = NULL # object | Serial number
user_type = NULL # object | User Type (optional)

try:
    # Device Details
    api_response = api_instance.get_device_details(user_token, site_id, serial_number, user_type=user_type)
    pprint(api_response)
except ApiException as e:
    print("Exception when calling DefaultApi->get_device_details: %s\n" % e)


# create an instance of the API class
api_instance = pylivoltek.DefaultApi(pylivoltek.ApiClient(configuration))
user_token = NULL # object | User token
site_id = NULL # object | Site ID
user_type = NULL # object | User Type (optional)

try:
    # Energy Storage Information
    api_response = api_instance.get_energy_storage(user_token, site_id, user_type=user_type)
    pprint(api_response)
except ApiException as e:
    print("Exception when calling DefaultApi->get_energy_storage: %s\n" % e)


# create an instance of the API class
api_instance = pylivoltek.DefaultApi(pylivoltek.ApiClient(configuration))
user_token = NULL # object | User token
site_id = NULL # object | Site ID
user_type = NULL # object | User Type (optional)

try:
    # Get grid import/export history for the last 3 days.
    api_response = api_instance.get_recent_energy_import_export(user_token, site_id, user_type=user_type)
    pprint(api_response)
except ApiException as e:
    print("Exception when calling DefaultApi->get_recent_energy_import_export: %s\n" % e)


# create an instance of the API class
api_instance = pylivoltek.DefaultApi(pylivoltek.ApiClient(configuration))
user_token = NULL # object | User token
site_id = NULL # object | Site ID
user_type = NULL # object | User Type (optional)

try:
    # Get solar generation history for the last 3 days.
    api_response = api_instance.get_recent_solar_generated_energy(user_token, site_id, user_type=user_type)
    pprint(api_response)
except ApiException as e:
    print("Exception when calling DefaultApi->get_recent_solar_generated_energy: %s\n" % e)


# create an instance of the API class
api_instance = pylivoltek.DefaultApi(pylivoltek.ApiClient(configuration))
user_token = NULL # object | User token
device_id = NULL # object | Device ID
user_type = NULL # object | User Type (optional)

try:
    # Device Generation or Consumption
    api_response = api_instance.hess_api_device_device_id_real_electricity_get(user_token, device_id, user_type=user_type)
    pprint(api_response)
except ApiException as e:
    print("Exception when calling DefaultApi->hess_api_device_device_id_real_electricity_get: %s\n" % e)


# create an instance of the API class
api_instance = pylivoltek.DefaultApi(pylivoltek.ApiClient(configuration))
user_token = NULL # object | User token
site_id = NULL # object | Site ID
page = NULL # object | The first device index to be returned in the results, default=1
size = NULL # object | Pagesize of each page
user_type = NULL # object | User Type (optional)

try:
    # Device List
    api_response = api_instance.hess_api_device_site_id_list_get(user_token, site_id, page, size, user_type=user_type)
    pprint(api_response)
except ApiException as e:
    print("Exception when calling DefaultApi->hess_api_device_site_id_list_get: %s\n" % e)


# create an instance of the API class
api_instance = pylivoltek.DefaultApi(pylivoltek.ApiClient(configuration))
body = pylivoltek.ApiLoginBody() # ApiLoginBody | 

try:
    # API User Login and Get Token
    api_response = api_instance.hess_api_login_post(body)
    pprint(api_response)
except ApiException as e:
    print("Exception when calling DefaultApi->hess_api_login_post: %s\n" % e)


# create an instance of the API class
api_instance = pylivoltek.DefaultApi(pylivoltek.ApiClient(configuration))
user_token = NULL # object | User token
site_id = NULL # object | Site ID
user_type = NULL # object | User Type (optional)

try:
    # Current Power Flow
    api_response = api_instance.hess_api_site_site_id_cur_powerflow_get(user_token, site_id, user_type=user_type)
    pprint(api_response)
except ApiException as e:
    print("Exception when calling DefaultApi->hess_api_site_site_id_cur_powerflow_get: %s\n" % e)


# create an instance of the API class
api_instance = pylivoltek.DefaultApi(pylivoltek.ApiClient(configuration))
user_token = NULL # object | User token
site_id = NULL # object | Site ID
user_type = NULL # object | User Type (optional)

try:
    # Site Generation Overview
    api_response = api_instance.hess_api_site_site_id_overview_get(user_token, site_id, user_type=user_type)
    pprint(api_response)
except ApiException as e:
    print("Exception when calling DefaultApi->hess_api_site_site_id_overview_get: %s\n" % e)


# create an instance of the API class
api_instance = pylivoltek.DefaultApi(pylivoltek.ApiClient(configuration))
user_token = NULL # object | User token
page = NULL # object | The first site index to be returned in the results
size = NULL # object | Pagesize of each page: - 5 - 10 - 30
user_type = NULL # object | User Type (optional)
power_station_type = NULL # object | Power Station Type: 1 - Grid-tied solar system 2 - Solar storage system 3 - EV charging hub 4 - EV charging hub with solar storage (optional)

try:
    # Site List
    api_response = api_instance.hess_api_user_sites_list_get(user_token, page, size, user_type=user_type, power_station_type=power_station_type)
    pprint(api_response)
except ApiException as e:
    print("Exception when calling DefaultApi->hess_api_user_sites_list_get: %s\n" % e)
```

## Documentation for API Endpoints

All URIs are relative to *https://api.livoltek-portal.com:8081*

Class | Method | HTTP request | Description
------------ | ------------- | ------------- | -------------
*DefaultApi* | [**get_device_details**](docs/DefaultApi.md#get_device_details) | **GET** /hess/api/device/{siteId}/{serialNumber}/details | Device Details
*DefaultApi* | [**get_energy_storage**](docs/DefaultApi.md#get_energy_storage) | **GET** /hess/api/site/{siteId}/ESS | Energy Storage Information
*DefaultApi* | [**get_recent_energy_import_export**](docs/DefaultApi.md#get_recent_energy_import_export) | **GET** /hess/api/site/{siteId}/reissueUtilityEnergy | Get grid import/export history for the last 3 days.
*DefaultApi* | [**get_recent_solar_generated_energy**](docs/DefaultApi.md#get_recent_solar_generated_energy) | **GET** /hess/api/site/{siteId}/reissueSolarEnergy | Get solar generation history for the last 3 days.
*DefaultApi* | [**hess_api_device_device_id_real_electricity_get**](docs/DefaultApi.md#hess_api_device_device_id_real_electricity_get) | **GET** /hess/api/device/{deviceId}/realElectricity | Device Generation or Consumption
*DefaultApi* | [**hess_api_device_site_id_list_get**](docs/DefaultApi.md#hess_api_device_site_id_list_get) | **GET** /hess/api/device/{siteId}/list | Device List
*DefaultApi* | [**hess_api_login_post**](docs/DefaultApi.md#hess_api_login_post) | **POST** /hess/api/login | API User Login and Get Token
*DefaultApi* | [**hess_api_site_site_id_cur_powerflow_get**](docs/DefaultApi.md#hess_api_site_site_id_cur_powerflow_get) | **GET** /hess/api/site/{siteId}/curPowerflow | Current Power Flow
*DefaultApi* | [**hess_api_site_site_id_overview_get**](docs/DefaultApi.md#hess_api_site_site_id_overview_get) | **GET** /hess/api/site/{siteId}/overview | Site Generation Overview
*DefaultApi* | [**hess_api_user_sites_list_get**](docs/DefaultApi.md#hess_api_user_sites_list_get) | **GET** /hess/api/userSites/list | Site List

## Documentation For Models

 - [ApiLoginBody](docs/ApiLoginBody.md)
 - [ApiResponse](docs/ApiResponse.md)
 - [CurrentPowerFlow](docs/CurrentPowerFlow.md)
 - [Device](docs/Device.md)
 - [DeviceDetails](docs/DeviceDetails.md)
 - [DeviceList](docs/DeviceList.md)
 - [EnergyStore](docs/EnergyStore.md)
 - [EnergyStoreBatteryType](docs/EnergyStoreBatteryType.md)
 - [EnergyStoreHistoryMap](docs/EnergyStoreHistoryMap.md)
 - [EnergyStoreHistoryMapItem](docs/EnergyStoreHistoryMapItem.md)
 - [GridImportExport](docs/GridImportExport.md)
 - [GridImportExportApiResponse](docs/GridImportExportApiResponse.md)
 - [GridImportExportList](docs/GridImportExportList.md)
 - [InlineResponse200](docs/InlineResponse200.md)
 - [InlineResponse2001](docs/InlineResponse2001.md)
 - [InlineResponse2001Data](docs/InlineResponse2001Data.md)
 - [InlineResponse2002](docs/InlineResponse2002.md)
 - [InlineResponse2003](docs/InlineResponse2003.md)
 - [InlineResponse2004](docs/InlineResponse2004.md)
 - [InlineResponse2005](docs/InlineResponse2005.md)
 - [InlineResponse2006](docs/InlineResponse2006.md)
 - [InlineResponse2007](docs/InlineResponse2007.md)
 - [Site](docs/Site.md)
 - [SiteList](docs/SiteList.md)
 - [SiteOverview](docs/SiteOverview.md)
 - [SolarGeneration](docs/SolarGeneration.md)
 - [SolarGenerationApiResponse](docs/SolarGenerationApiResponse.md)
 - [SolarGenerationList](docs/SolarGenerationList.md)

## Documentation For Authorization


## token



## Author
