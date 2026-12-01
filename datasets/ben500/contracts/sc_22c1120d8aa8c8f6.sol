contract BlocklancerToken {
    uint public startTime;   

     
    function TimeLeftBeforeCrowdsale() external constant returns (uint256) {
        if(startTime > block.timestamp)
            return startTime;
        else
            return 0;
    }
}