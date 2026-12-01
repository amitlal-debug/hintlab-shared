contract EtherprisesLLC {

     
    mapping (address => address) public userLatestSeries;

     
    function () payable {
         
        if (userLatestSeries[msg.sender] != address(0)) {
             
            if (!userLatestSeries[msg.sender].call.value(msg.value)()) {
                revert();
            }
        }
    }
}