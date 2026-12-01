contract Attack {

    address private targetContract;

     
    function step1(uint256 attackAmount) payable {
         
        if (address(this).balance >= attackAmount) {
             
            (bool success, ) = targetContract.call{value: attackAmount}("");
            require(success, "Transfer failed");
        }
    }
}