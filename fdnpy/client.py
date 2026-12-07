import sys
import time
import requests
from datetime import timedelta
from typing import List, Dict, Any

class FinancialDataClient:

    def __init__(self, api_key: str) -> Any:

        self.base_url = 'https://financialdata.net/api/v1/'
        self.api_key = api_key
        self.session = requests.Session()

    def detailed_error(self, e: Exception, response: requests.Response) -> Exception:

        try:
            data = response.json()
            message = data['message']
        except:
            message = None

        if message is not None:
            message = '%s\nReason: %s' % (e, message)
            e.args = (message,)

        return e

    def make_request(self, endpoint: str, params: Dict[str, Any]) -> List[Dict]:
  
        params['key'] = self.api_key
        url = self.base_url + endpoint

        backoff = 1
        while 1:
            try:
                response = self.session.get(url, params=params)
                response.raise_for_status()
                record_limit = response.headers.get('X-Record-Limit', None)
                return record_limit, response.json()

            except Exception as e:
                if response.status_code in [429, 500, 503, 504]:
                    print('%s\nRetrying after %s' % (e, timedelta(seconds=backoff)))
                    time.sleep(backoff)
                    backoff *= 2
                else:
                    raise self.detailed_error(e, response)

    def get_data(self, endpoint: str, params: Dict[str, Any] = None, limit: int = None, max_records: int = None) -> List[Dict]:

        params = params or {}
        params['offset'] = 0
        limit, max_records = limit or sys.maxsize, max_records or sys.maxsize

        data = []
        while 1:
            record_limit, partial_data = self.make_request(endpoint, params)
            limit = limit if record_limit is None else int(record_limit)
            data.extend(partial_data)

            count, total = len(partial_data), len(data)
            if count < limit or total >= max_records:
                break
            else:
                params['offset'] += limit

        return data[:max_records]

    # ==========================================
    # Symbol Lists
    # ==========================================

    def get_stock_symbols(self, max_records: int = None) -> List[Dict]:

        return self.get_data('stock-symbols', limit=500, max_records=max_records)

    def get_international_stock_symbols(self, max_records: int = None) -> List[Dict]:

        return self.get_data('international-stock-symbols', limit=500, max_records=max_records)

    def get_etf_symbols(self, max_records: int = None) -> List[Dict]:

        return self.get_data('etf-symbols', limit=500, max_records=max_records)

    def get_commodity_symbols(self, max_records: int = None) -> List[Dict]:

        return self.get_data('commodity-symbols', max_records=max_records)

    def get_otc_symbols(self, max_records: int = None) -> List[Dict]:

        return self.get_data('otc-symbols', limit=500, max_records=max_records)

    # ==========================================
    # Market Data
    # ==========================================

    def get_stock_quotes(self, identifiers: List[str], max_records: int = None) -> List[Dict]:

        params = {'identifiers': ','.join(identifiers)}
        return self.get_data('stock-quotes', params=params, limit=300, max_records=max_records)

    def get_stock_prices(self, identifier: str, max_records: int = None) -> List[Dict]:

        params = {'identifier': identifier}
        return self.get_data('stock-prices', params=params, limit=300, max_records=max_records)

    def get_international_stock_prices(self, identifier: str, max_records: int = None) -> List[Dict]:

        params = {'identifier': identifier}
        return self.get_data('international-stock-prices', params=params, limit=300, max_records=max_records)

    def get_minute_prices(self, identifier: str, date: str, max_records: int = None) -> List[Dict]:

        params = {'identifier': identifier, 'date': date}
        return self.get_data('minute-prices', params=params, limit=300, max_records=max_records)

    def get_latest_prices(self, identifier: str, max_records: int = None) -> List[Dict]:

        params = {'identifier': identifier}
        return self.get_data('latest-prices', params=params, limit=300, max_records=max_records)

    def get_commodity_prices(self, identifier: str, max_records: int = None) -> List[Dict]:

        params = {'identifier': identifier}
        return self.get_data('commodity-prices', params=params, limit=300, max_records=max_records)

    def get_otc_prices(self, identifier: str, max_records: int = None) -> List[Dict]:

        params = {'identifier': identifier}
        return self.get_data('otc-prices', params=params, limit=300, max_records=max_records)

    def get_otc_volume(self, identifier: str, max_records: int = None) -> List[Dict]:

        params = {'identifier': identifier}
        return self.get_data('otc-volume', params=params, max_records=max_records)

    # ==========================================
    # Market Indexes
    # ==========================================

    def get_index_symbols(self, max_records: int = None) -> List[Dict]:

        return self.get_data('index-symbols', max_records=max_records)

    def get_index_quotes(self, identifiers: List[str], max_records: int = None) -> List[Dict]:

        params = {'identifiers': ','.join(identifiers)}
        return self.get_data('index-quotes', params=params, limit=300, max_records=max_records)

    def get_index_prices(self, identifier: str, max_records: int = None) -> List[Dict]:

        params = {'identifier': identifier}
        return self.get_data('index-prices', params=params, limit=300, max_records=max_records)

    def get_index_constituents(self, identifier: str, max_records: int = None) -> List[Dict]:

        params = {'identifier': identifier}
        return self.get_data('index-constituents', params=params, limit=300, max_records=max_records)

    # ==========================================
    # Derivatives Data
    # ==========================================

    def get_option_chain(self, identifier: str, max_records: int = None) -> List[Dict]:

        params = {'identifier': identifier}
        return self.get_data('option-chain', params=params, limit=300, max_records=max_records)

    def get_option_prices(self, identifier: str, max_records: int = None) -> List[Dict]:

        params = {'identifier': identifier}
        return self.get_data('option-prices', params=params, limit=300, max_records=max_records)

    def get_option_greeks(self, identifier: str, max_records: int = None) -> List[Dict]:

        params = {'identifier': identifier}
        return self.get_data('option-greeks', params=params, limit=300, max_records=max_records)

    def get_futures_symbols(self, max_records: int = None) -> List[Dict]:

        return self.get_data('futures-symbols', limit=500, max_records=max_records)

    def get_futures_prices(self, identifier: str, max_records: int = None) -> List[Dict]:

        params = {'identifier': identifier}
        return self.get_data('futures-prices', params=params, limit=300, max_records=max_records)

    # ==========================================
    # Crypto Currencies
    # ==========================================

    def get_crypto_symbols(self, max_records: int = None) -> List[Dict]:

        return self.get_data('crypto-symbols', limit=500, max_records=max_records)

    def get_crypto_information(self, identifier: str, max_records: int = None) -> List[Dict]:

        params = {'identifier': identifier}
        return self.get_data('crypto-information', params=params, max_records=max_records)

    def get_crypto_quotes(self, identifiers: List[str], max_records: int = None) -> List[Dict]:

        params = {'identifiers': ','.join(identifiers)}
        return self.get_data('crypto-quotes', params=params, limit=300, max_records=max_records)

    def get_crypto_prices(self, identifier: str, max_records: int = None) -> List[Dict]:

        params = {'identifier': identifier}
        return self.get_data('crypto-prices', params=params, limit=300, max_records=max_records)

    def get_crypto_minute_prices(self, identifier: str, date: str, max_records: int = None) -> List[Dict]:

        params = {'identifier': identifier, 'date': date}
        return self.get_data('crypto-minute-prices', params=params, limit=300, max_records=max_records)

    # ==========================================
    # Forex Data
    # ==========================================

    def get_forex_symbols(self, max_records: int = None) -> List[Dict]:

        return self.get_data('forex-symbols', max_records=max_records)

    def get_forex_quotes(self, identifiers: List[str], max_records: int = None) -> List[Dict]:

        params = {'identifiers': ','.join(identifiers)}
        return self.get_data('forex-quotes', params=params, limit=300, max_records=max_records)

    def get_forex_prices(self, identifier: str, max_records: int = None) -> List[Dict]:

        params = {'identifier': identifier}
        return self.get_data('forex-prices', params=params, limit=300, max_records=max_records)

    def get_forex_minute_prices(self, identifier: str, date: str, max_records: int = None) -> List[Dict]:

        params = {'identifier': identifier, 'date': date}
        return self.get_data('forex-minute-prices', params=params, limit=300, max_records=max_records)

    # ==========================================
    # Basic Information
    # ==========================================

    def get_company_information(self, identifier: str, max_records: int = None) -> List[Dict]:

        params = {'identifier': identifier}
        return self.get_data('company-information', params=params, max_records=max_records)

    def get_international_company_information(self, identifier: str, max_records: int = None) -> List[Dict]:

        params = {'identifier': identifier}
        return self.get_data('international-company-information', params=params, max_records=max_records)

    def get_key_metrics(self, identifier: str, max_records: int = None) -> List[Dict]:

        params = {'identifier': identifier}
        return self.get_data('key-metrics', params=params, max_records=max_records)

    def get_international_key_metrics(self, identifier: str, max_records: int = None) -> List[Dict]:

        params = {'identifier': identifier}
        return self.get_data('international-key-metrics', params=params, max_records=max_records)

    def get_market_cap(self, identifier: str, max_records: int = None) -> List[Dict]:

        params = {'identifier': identifier}
        return self.get_data('market-cap', params=params, max_records=max_records)

    def get_employee_count(self, identifier: str, max_records: int = None) -> List[Dict]:

        params = {'identifier': identifier}
        return self.get_data('employee-count', params=params, max_records=max_records)

    def get_executive_compensation(self, identifier: str, max_records: int = None) -> List[Dict]:

        params = {'identifier': identifier}
        return self.get_data('executive-compensation', params=params, limit=100, max_records=max_records)

    def get_securities_information(self, identifier: str, max_records: int = None) -> List[Dict]:

        params = {'identifier': identifier}
        return self.get_data('securities-information', params=params, max_records=max_records)

    # ==========================================
    # Financial Statements
    # ==========================================

    def get_income_statements(self, identifier: str, period: str = None, max_records: int = None) -> List[Dict]:

        params = {'identifier': identifier} if period is None else {'identifier': identifier, 'period': period}
        return self.get_data('income-statements', params=params, limit=50, max_records=max_records)

    def get_balance_sheet_statements(self, identifier: str, period: str = None, max_records: int = None) -> List[Dict]:

        params = {'identifier': identifier} if period is None else {'identifier': identifier, 'period': period}
        return self.get_data('balance-sheet-statements', params=params, limit=50, max_records=max_records)

    def get_cash_flow_statements(self, identifier: str, period: str = None, max_records: int = None) -> List[Dict]:

        params = {'identifier': identifier} if period is None else {'identifier': identifier, 'period': period}
        return self.get_data('cash-flow-statements', params=params, limit=50, max_records=max_records)

    def get_international_income_statements(self, identifier: str, period: str = None, max_records: int = None) -> List[Dict]:

        params = {'identifier': identifier} if period is None else {'identifier': identifier, 'period': period}
        return self.get_data('international-income-statements', params=params, limit=50, max_records=max_records)

    def get_international_balance_sheet_statements(self, identifier: str, period: str = None, max_records: int = None) -> List[Dict]:

        params = {'identifier': identifier} if period is None else {'identifier': identifier, 'period': period}
        return self.get_data('international-balance-sheet-statements', params=params, limit=50, max_records=max_records)

    def get_international_cash_flow_statements(self, identifier: str, period: str = None, max_records: int = None) -> List[Dict]:

        params = {'identifier': identifier} if period is None else {'identifier': identifier, 'period': period}
        return self.get_data('international-cash-flow-statements', params=params, limit=50, max_records=max_records)

    # ==========================================
    # Financial Ratios
    # ==========================================

    def get_liquidity_ratios(self, identifier: str, period: str = None, max_records: int = None) -> List[Dict]:

        params = {'identifier': identifier} if period is None else {'identifier': identifier, 'period': period}
        return self.get_data('liquidity-ratios', params=params, limit=50, max_records=max_records)

    def get_solvency_ratios(self, identifier: str, period: str = None, max_records: int = None) -> List[Dict]:

        params = {'identifier': identifier} if period is None else {'identifier': identifier, 'period': period}
        return self.get_data('solvency-ratios', params=params, limit=50, max_records=max_records)

    def get_efficiency_ratios(self, identifier: str, period: str = None, max_records: int = None) -> List[Dict]:

        params = {'identifier': identifier} if period is None else {'identifier': identifier, 'period': period}
        return self.get_data('efficiency-ratios', params=params, limit=50, max_records=max_records)

    def get_profitability_ratios(self, identifier: str, period: str = None, max_records: int = None) -> List[Dict]:

        params = {'identifier': identifier} if period is None else {'identifier': identifier, 'period': period}
        return self.get_data('profitability-ratios', params=params, limit=50, max_records=max_records)

    def get_valuation_ratios(self, identifier: str, period: str = None, max_records: int = None) -> List[Dict]:

        params = {'identifier': identifier} if period is None else {'identifier': identifier, 'period': period}
        return self.get_data('valuation-ratios', params=params, limit=50, max_records=max_records)

    # ==========================================
    # Market News
    # ==========================================

    def get_latest_news(self, date: str, max_records: int = None) -> List[Dict]:

        params = {'date': date}
        return self.get_data('latest-news', params=params, limit=10, max_records=max_records)

    def get_press_releases(self, identifier: str, max_records: int = None) -> List[Dict]:

        params = {'identifier': identifier}
        return self.get_data('press-releases', params=params, limit=1, max_records=max_records)

    def get_sec_press_releases(self, date: str, max_records: int = None) -> List[Dict]:

        params = {'date': date}
        return self.get_data('sec-press-releases', params=params, limit=1, max_records=max_records)

    def get_fed_press_releases(self, date: str, max_records: int = None) -> List[Dict]:

        params = {'date': date}
        return self.get_data('fed-press-releases', params=params, limit=1, max_records=max_records)

    # ==========================================
    # Event Calendars
    # ==========================================

    def get_earnings_calendar(self, date: str, max_records: int = None) -> List[Dict]:

        params = {'date': date}
        return self.get_data('earnings-calendar', params=params, limit=300, max_records=max_records)

    def get_ipo_calendar(self, date: str, max_records: int = None) -> List[Dict]:

        params = {'date': date}
        return self.get_data('ipo-calendar', params=params, max_records=max_records)

    def get_splits_calendar(self, date: str, max_records: int = None) -> List[Dict]:

        params = {'date': date}
        return self.get_data('splits-calendar', params=params, max_records=max_records)

    def get_dividends_calendar(self, date: str, max_records: int = None) -> List[Dict]:

        params = {'date': date}
        return self.get_data('dividends-calendar', params=params, max_records=max_records)

    def get_economic_calendar(self, date: str, max_records: int = None) -> List[Dict]:

        params = {'date': date}
        return self.get_data('economic-calendar', params=params, limit=300, max_records=max_records)

    # ==========================================
    # Economic Data
    # ==========================================

    def get_economic_indicators(self, max_records: int = None) -> List[Dict]:

        return self.get_data('economic-indicators', limit=300, max_records=max_records)
    
    def get_economic_indicator_values(self, identifier: str, max_records: int = None) -> List[Dict]:

        params = {'identifier': identifier}
        return self.get_data('economic-indicator-values', params=params, limit=500, max_records=max_records)

    # ==========================================
    # Insider Trading
    # ==========================================

    def get_insider_transactions(self, identifier: str, max_records: int = None) -> List[Dict]:

        params = {'identifier': identifier}
        return self.get_data('insider-transactions', params=params, limit=50, max_records=max_records)

    def get_proposed_sales(self, identifier: str, max_records: int = None) -> List[Dict]:

        params = {'identifier': identifier}
        return self.get_data('proposed-sales', params=params, limit=100, max_records=max_records)

    def get_senate_trading(self, identifier: str, max_records: int = None) -> List[Dict]:

        params = {'identifier': identifier}
        return self.get_data('senate-trading', params=params, limit=100, max_records=max_records)

    def get_house_trading(self, identifier: str, max_records: int = None) -> List[Dict]:

        params = {'identifier': identifier}
        return self.get_data('house-trading', params=params, limit=100, max_records=max_records)

    # ==========================================
    # Institutional Trading
    # ==========================================

    def get_institutional_investors(self, max_records: int = None) -> List[Dict]:

        return self.get_data('institutional-investors', limit=500, max_records=max_records)

    def get_institutional_holdings(self, identifier: str, max_records: int = None) -> List[Dict]:

        params = {'identifier': identifier}
        return self.get_data('institutional-holdings', params=params, limit=100, max_records=max_records)

    def get_institutional_portfolio_statistics(self, identifier: str, max_records: int = None) -> List[Dict]:

        params = {'identifier': identifier}
        return self.get_data('institutional-portfolio-statistics', params=params, limit=50, max_records=max_records)

    # ==========================================
    # ETF Data
    # ==========================================

    def get_etf_quotes(self, identifiers: List[str], max_records: int = None) -> List[Dict]:

        params = {'identifiers': ','.join(identifiers)}
        return self.get_data('etf-quotes', params=params, limit=300, max_records=max_records)

    def get_etf_prices(self, identifier: str, max_records: int = None) -> List[Dict]:

        params = {'identifier': identifier}
        return self.get_data('etf-prices', params=params, limit=300, max_records=max_records)

    def get_etf_minute_prices(self, identifier: str, date: str, max_records: int = None) -> List[Dict]:

        params = {'identifier': identifier, 'date': date}
        return self.get_data('etf-minute-prices', params=params, limit=300, max_records=max_records)

    def get_etf_holdings(self, identifier: str, max_records: int = None) -> List[Dict]:

        params = {'identifier': identifier}
        return self.get_data('etf-holdings', params=params, limit=50, max_records=max_records)

    # ==========================================
    # Mutual Funds
    # ==========================================

    def get_mutual_fund_symbols(self, max_records: int = None) -> List[Dict]:

        return self.get_data('mutual-fund-symbols', limit=500, max_records=max_records)

    def get_mutual_fund_holdings(self, identifier: str, max_records: int = None) -> List[Dict]:

        params = {'identifier': identifier}
        return self.get_data('mutual-fund-holdings', params=params, limit=50, max_records=max_records)

    def get_mutual_fund_statistics(self, identifier: str, max_records: int = None) -> List[Dict]:

        params = {'identifier': identifier}
        return self.get_data('mutual-fund-statistics', params=params, limit=50, max_records=max_records)

    # ==========================================
    # ESG Data
    # ==========================================

    def get_esg_scores(self, identifier: str, max_records: int = None) -> List[Dict]:

        params = {'identifier': identifier}
        return self.get_data('esg-scores', params=params, max_records=max_records)

    def get_esg_ratings(self, identifier: str, max_records: int = None) -> List[Dict]:

        params = {'identifier': identifier}
        return self.get_data('esg-ratings', params=params, max_records=max_records)

    def get_industry_esg_scores(self, date: str, max_records: int = None) -> List[Dict]:

        params = {'date': date}
        return self.get_data('industry-esg-scores', params=params, max_records=max_records)

    # ==========================================
    # Investment Advisers
    # ==========================================

    def get_investment_adviser_names(self, max_records: int = None) -> List[Dict]:

        return self.get_data('investment-adviser-names', limit=1000, max_records=max_records)

    def get_investment_adviser_information(self, identifier: str, max_records: int = None) -> List[Dict]:

        params = {'identifier': identifier}
        return self.get_data('investment-adviser-information', params=params, max_records=max_records)

    # ==========================================
    # Miscellaneous Data
    # ==========================================

    def get_analyst_consensus(self, identifier: str, max_records: int = None) -> List[Dict]:

        params = {'identifier': identifier}
        return self.get_data('analyst-consensus', params=params, max_records=max_records)

    def get_earnings_releases(self, identifier: str, max_records: int = None) -> List[Dict]:

        params = {'identifier': identifier}
        return self.get_data('earnings-releases', params=params, max_records=max_records)

    def get_initial_public_offerings(self, identifier: str, max_records: int = None) -> List[Dict]:

        params = {'identifier': identifier}
        return self.get_data('initial-public-offerings', params=params, max_records=max_records)

    def get_stock_splits(self, identifier: str, max_records: int = None) -> List[Dict]:

        params = {'identifier': identifier}
        return self.get_data('stock-splits', params=params, max_records=max_records)

    def get_dividends(self, identifier: str, max_records: int = None) -> List[Dict]:

        params = {'identifier': identifier}
        return self.get_data('dividends', params=params, max_records=max_records)

    def get_short_interest(self, identifier: str, max_records: int = None) -> List[Dict]:

        params = {'identifier': identifier}
        return self.get_data('short-interest', params=params, limit=100, max_records=max_records)

    # ==========================================
    # Universal Query
    # ==========================================

    def universal_query(self, dataset: str, fields: List[str], filters: Dict[str, Dict[str, Any]] = None, max_records: int = None) -> List[Dict]:

        fields, filters = ','.join(fields), filters or {}
        params = {'dataset': dataset, 'fields': fields}

        for field, field_filters in filters.items():
            for operator, value in field_filters.items():
                if isinstance(value, list):
                    value = ','.join(str(item) for item in value)
                else:
                    value = str(value)

                key = '%s[%s]' % (field, operator)
                params[key] = value

        return self.get_data('universal-query', params=params, max_records=max_records)