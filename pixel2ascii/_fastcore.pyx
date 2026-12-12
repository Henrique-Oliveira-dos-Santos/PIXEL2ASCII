# cython: language_level=3, boundscheck=False, wraparound=False, initializedcheck=False, cdivision=True
"""Núcleo nativo Cython/C para mapear luminância em caracteres ASCII."""

cpdef str rgb_to_ascii(const unsigned char[:, :, ::1] pixels, bytes charset):
    cdef Py_ssize_t height = pixels.shape[0]
    cdef Py_ssize_t width = pixels.shape[1]
    cdef Py_ssize_t y, x, pos = 0
    cdef unsigned int lum, idx
    cdef const unsigned char[::1] ramp = charset
    cdef Py_ssize_t ramp_len = ramp.shape[0]
    cdef bytearray output = bytearray(height * (width + 1))
    cdef unsigned char[::1] out = output

    if ramp_len < 2:
        raise ValueError("O conjunto de caracteres precisa ter pelo menos dois símbolos.")

    with nogil:
        for y in range(height):
            for x in range(width):
                lum = (
                    2126 * pixels[y, x, 0]
                    + 7152 * pixels[y, x, 1]
                    + 722 * pixels[y, x, 2]
                    + 5000
                ) // 10000
                idx = (lum * (ramp_len - 1) + 127) // 255
                out[pos] = ramp[idx]
                pos += 1
            if y + 1 < height:
                out[pos] = 10
                pos += 1

    return bytes(output[:pos]).decode("ascii")
