# gzip members

Use bounded raw DEFLATE and the next byte position to locate each trailer. Validate header flags, optional header CRC, trailer CRC32 and ISIZE. Pass the remaining aggregate budget into each inflate call. Decode UTF-8 after joining verified member outputs so a scalar can span members.

Write gzip CRC32 and ISIZE in little-endian order. Write zlib Adler-32 in big-endian order. Derive the decode window from CINFO before inflating, and use the completed DEFLATE position to verify that a complete zlib buffer ends at its trailer.
