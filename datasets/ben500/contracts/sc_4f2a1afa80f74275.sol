contract StupidCrowdsale {

     
    uint256 constant public SALE_START = 1514764800;

     
    function getRate() public returns (uint16) {
        if (block.timestamp < SALE_START)
            return 1000;  
        return 500;  
    }
}