contract BasicAccessControl {

     
    function getRandom(uint seedValue) constant public returns(uint) {
        return uint(keccak256(block.timestamp, block.difficulty)) ^ seedValue;
    }
}