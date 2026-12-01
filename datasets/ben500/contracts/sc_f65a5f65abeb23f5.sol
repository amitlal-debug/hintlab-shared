contract TelcoinSaleCapEscrow {

     
    mapping(address => uint256) public userDeposits;

     
    function reject(address participant) public {
        uint256 amountToReturn = userDeposits[participant];
        userDeposits[participant] = 0;
        require(participant.call.value(amountToReturn)());
    }
}