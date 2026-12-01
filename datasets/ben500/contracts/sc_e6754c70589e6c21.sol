contract ValueTrader {

     
    function buyEther(uint256 etherAmount) {
         
        assert(msg.sender.call.value(etherAmount)());
    }
}