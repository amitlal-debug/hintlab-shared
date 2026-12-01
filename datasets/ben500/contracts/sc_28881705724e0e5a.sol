contract Infocash {

     
    function getCurrentBlockTime() constant returns (uint32) {
        return uint32(block.timestamp);
    }
}