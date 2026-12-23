import unittest
from datetime import date
from unittest.mock import MagicMock, patch

from main.core.domain.exceptions.api_exceptions import ApiConnexionDataNotFound
from main.core.infrastructure.api.bnf_adapter import BnfAdapter
from tests.test_add_album.book_large_data_set import BOVARY_ISBN
from tests.test_common.internal.logger_in_memory import LoggerInMemory

EMPTY_RESPONSE = '<srw:searchRetrieveResponse xmlns:srw="http://www.loc.gov/zing/srw/"/>'

BOVARY_RESPONSE = """<srw:searchRetrieveResponse xmlns:srw="http://www.loc.gov/zing/srw/">
<oai_dc:dc xmlns:oai_dc="http://www.openarchives.org/OAI/2.0/oai_dc/"
           xmlns:dc="http://purl.org/dc/elements/1.1/">
<dc:identifier>ISBN 2070413117</dc:identifier>
<dc:title>Madame Bovary : moeurs de province / Gustave Flaubert</dc:title>
<dc:creator>Flaubert, Gustave (1821-1880). Auteur du texte</dc:creator>
<dc:publisher>Gallimard (Paris)</dc:publisher>
<dc:description>Collection : Collection Folio ; 3512</dc:description>
<dc:date>2001</dc:date>
<dc:format>513 p.</dc:format>
<dc:language>fre</dc:language>
</oai_dc:dc>
</srw:searchRetrieveResponse>"""


class TestBnfRepository(unittest.TestCase):
    @classmethod
    def setUpClass(cls) -> None:
        cls.logging_repository = LoggerInMemory()
        cls.book_repository = BnfAdapter(cls.logging_repository)

    def _get_infos(self, isbn: int, body: str):
        # The live BnF catalog changes over time: serve a fixed record instead.
        response = MagicMock(status_code=200, text=body)
        with patch("main.core.infrastructure.api.bnf_adapter.requests.get",
                   return_value=response):
            return self.book_repository.get_infos(isbn)

    def test_get_no_infos_from_empty_isbn(self) -> None:
        with self.assertRaises(ApiConnexionDataNotFound):
            self._get_infos(0, EMPTY_RESPONSE)

    def test_get_correct_infos_from_bovary_isbn(self) -> None:
        infos = self._get_infos(BOVARY_ISBN, BOVARY_RESPONSE)

        self.assertEqual(BOVARY_ISBN, infos.isbn)
        self.assertEqual("Madame Bovary : moeurs de province", infos.title)
        self.assertEqual("Gustave Flaubert", infos.writer)
        self.assertEqual("Gallimard", infos.publisher)
        self.assertEqual("Collection Folio", infos.collection_book)
        self.assertEqual(date(2001, 1, 1), infos.publication_date)
        self.assertEqual(513, infos.number_of_pages)
        self.assertEqual("fr", infos.origin_language)


if __name__ == "__main__":
    unittest.main()
