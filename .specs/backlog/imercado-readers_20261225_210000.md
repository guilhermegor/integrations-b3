# iMercado readers

Offline part of issue #2. The design is `.specs/integrations-b3/design.md` in
`guilhermegor/greenfield`.

- [x] `read_imbarq014`: records 18, 31 and 19 of the v1.00 layout
- [x] `read_rcf`: fund capital risk CSV, also the IMBARQ016 layout
- [x] `LayoutError`, tests and documentation
- [ ] Portal download of the files (#2)
- [ ] Check both readers against files delivered to a participant

## Notes

- Positions 198 and 199 of records 18 and 31 are `1` or `2`, not `S` or `N`: sheet
  `YesOrNoIndicator` of B3's `ExternalCodListiMercado_Arquivos_20250801.xlsx` (1 yes, 2 no).
- `read_imbarq014` was tested only on B3's public example.
- `read_rcf` read two real files of the portal: `DataReferencia` comes as `dd/mm/yyyy hh:mm:ss`. The
  ISO format is also accepted.
