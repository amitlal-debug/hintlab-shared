contract Overflow_mul {

     
    function mul_overflow() returns (uint256 result) {
        uint256 largeNumber = 2**255 - 1;
        return largeNumber * 2;
    }
}